"""Deterministic multi-rate scheduler for physiological subsystem components.

Processes are trusted Python callables registered by application code. Every
process at the same timestamp reads one immutable state snapshot; their outputs
are validated and committed together after all due processes have run.
"""
from collections.abc import Callable, Mapping
from dataclasses import dataclass
import math
from types import MappingProxyType

from backend.universe.ontology import Quantity
from backend.universe.units import DEFAULT_UNITS, UnitRegistry
from .state import PhysiologicalStateRegistry, build_reference_state_registry
from .systems import build_reference_organism_registry


ProcessFunction = Callable[[float, Mapping[str, Quantity]], Mapping[str, Quantity]]


@dataclass(frozen=True)
class ScheduledProcess:
    process_id: str
    system_id: str
    interval_s: float
    phase_s: float
    reads: tuple[str, ...]
    writes: tuple[str, ...]
    step: ProcessFunction
    priority: int = 0


class MultiRateScheduler:
    def __init__(
        self,
        *,
        state: PhysiologicalStateRegistry | None = None,
        units: UnitRegistry = DEFAULT_UNITS,
    ) -> None:
        self.state = state or build_reference_state_registry()
        self.systems = build_reference_organism_registry()
        self.units = units
        self.processes: dict[str, ScheduledProcess] = {}
        self._writers: dict[str, str] = {}

    def add_process(self, process: ScheduledProcess) -> None:
        if not process.process_id.strip():
            raise ValueError("process ID is required")
        if process.process_id in self.processes:
            raise ValueError(f"Duplicate process ID: {process.process_id}")
        if process.system_id not in self.systems.systems:
            raise ValueError(f"Unknown process system: {process.system_id}")
        if not math.isfinite(process.interval_s) or process.interval_s < 1e-12:
            raise ValueError("process interval must be finite and positive")
        if not math.isfinite(process.phase_s) or process.phase_s < 0 or process.phase_s >= process.interval_s:
            raise ValueError("process phase must be finite, non-negative and smaller than its interval")
        if not callable(process.step):
            raise ValueError("process step must be callable")
        if not process.writes:
            raise ValueError("process must declare at least one output variable")
        if len(set(process.reads)) != len(process.reads) or len(set(process.writes)) != len(process.writes):
            raise ValueError("process read/write declarations must be unique")
        for variable_id in process.reads + process.writes:
            try:
                spec = self.state.variables[variable_id]
            except KeyError as exc:
                raise ValueError(f"Unknown process variable: {variable_id}") from exc
            if process.system_id not in spec.owning_systems:
                raise ValueError(f"System {process.system_id} does not own variable {variable_id}")
        conflicts = {variable_id: self._writers[variable_id]
                     for variable_id in process.writes if variable_id in self._writers}
        if conflicts:
            raise ValueError(f"Multiple writers are not allowed: {conflicts}")
        for variable_id in process.writes:
            self._writers[variable_id] = process.process_id
        self.processes[process.process_id] = process

    def run(
        self,
        initial_state: Mapping[str, Quantity],
        *,
        duration_s: float,
        max_events: int = 100000,
    ) -> dict[str, object]:
        if not math.isfinite(duration_s) or duration_s < 0:
            raise ValueError("duration_s must be finite and non-negative")
        if not isinstance(max_events, int) or max_events < 1:
            raise ValueError("max_events must be a positive integer")
        state: dict[str, Quantity] = {}
        for variable_id, value in initial_state.items():
            if not isinstance(value, Quantity):
                raise ValueError(f"Initial state for {variable_id} must be a Quantity")
            try:
                spec = self.state.variables[variable_id]
            except KeyError as exc:
                raise ValueError(f"Unknown initial state variable: {variable_id}") from exc
            if not value.dimension.compatible_with(spec.dimension):
                raise ValueError(f"Initial state dimension mismatch: {variable_id}")
            state[variable_id] = self.units.convert(value, spec.unit)

        next_due = {process_id: process.phase_s for process_id, process in self.processes.items()}
        events: list[dict[str, object]] = []
        executions = 0
        tolerance = 1e-12

        while next_due:
            current_time = min(next_due.values())
            if current_time > duration_s + tolerance:
                break
            due_ids = [
                process_id for process_id, due_time in next_due.items()
                if math.isclose(due_time, current_time, rel_tol=0.0, abs_tol=tolerance)
            ]
            due_processes = sorted(
                (self.processes[process_id] for process_id in due_ids),
                key=lambda item: (item.priority, item.process_id),
            )
            snapshot = MappingProxyType(dict(state))
            pending: dict[str, Quantity] = {}
            event_records: list[dict[str, object]] = []

            for process in due_processes:
                executions += 1
                if executions > max_events:
                    raise RuntimeError("scheduler exceeded max_events")
                missing = set(process.reads) - snapshot.keys()
                if missing:
                    raise ValueError(f"Process {process.process_id} missing input state: {sorted(missing)}")
                output = process.step(current_time, snapshot)
                if not isinstance(output, Mapping):
                    raise ValueError(f"Process {process.process_id} must return a mapping")
                undeclared = set(output) - set(process.writes)
                if undeclared:
                    raise ValueError(f"Process {process.process_id} wrote undeclared variables: {sorted(undeclared)}")
                if not output:
                    raise ValueError(f"Process {process.process_id} returned no state updates")
                converted: dict[str, Quantity] = {}
                for variable_id, value in output.items():
                    if not isinstance(value, Quantity):
                        raise ValueError(f"Process output for {variable_id} must be a Quantity")
                    spec = self.state.variables[variable_id]
                    if not value.dimension.compatible_with(spec.dimension):
                        raise ValueError(f"Process output dimension mismatch: {variable_id}")
                    converted[variable_id] = self.units.convert(value, spec.unit)
                pending.update(converted)
                event_records.append({
                    "process_id": process.process_id,
                    "system_id": process.system_id,
                    "priority": process.priority,
                    "writes": {
                        key: {"value": value.value, "unit": value.unit}
                        for key, value in converted.items()
                    },
                })

            state.update(pending)
            events.append({
                "time_s": round(current_time, 12),
                "processes": event_records,
                "commit_policy": "simultaneous_snapshot_then_atomic_update",
            })
            for process in due_processes:
                advanced = round(next_due[process.process_id] + process.interval_s, 12)
                if advanced <= next_due[process.process_id]:
                    raise ValueError("process interval is below scheduler time resolution")
                next_due[process.process_id] = advanced

        return {
            "scheduler": "deterministic_multi_rate_snapshot_scheduler",
            "duration_s": duration_s,
            "execution_count": executions,
            "event_count": len(events),
            "events": events,
            "final_state": {
                key: {"value": value.value, "unit": value.unit}
                for key, value in state.items()
            },
            "limitations": [
                "process functions are trusted application code, not user-supplied expressions",
                "all processes due at one timestamp read the same pre-update snapshot",
                "single-writer policy avoids conflicting writes but does not solve coupled equations",
                "no adaptive integration, event queue, delay solver, stiffness detection or stability proof",
                "synthetic scheduler tests do not validate physiological mechanisms",
            ],
        }
