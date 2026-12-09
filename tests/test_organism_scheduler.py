import pytest

from backend.organism.scheduler import MultiRateScheduler, ScheduledProcess
from backend.organism.state import FLOW, FREQUENCY
from backend.universe.ontology import MASS, Quantity


def _scheduler():
    return MultiRateScheduler()


def _initial():
    return {"heart_rate": Quantity(60.0, "bpm", FREQUENCY)}


def _neural_process(interval=0.1):
    return ScheduledProcess(
        process_id="neural_rate",
        system_id="nervous",
        interval_s=interval,
        phase_s=0.0,
        reads=(),
        writes=("heart_rate",),
        step=lambda t, state: {"heart_rate": Quantity(72.0, "bpm", FREQUENCY)},
        priority=0,
    )


def _cardiac_process(interval=1.0, priority=1):
    return ScheduledProcess(
        process_id="cardiac_response",
        system_id="cardiovascular",
        interval_s=interval,
        phase_s=0.0,
        reads=("heart_rate",),
        writes=("cardiac_output",),
        step=lambda t, state: {
            "cardiac_output": Quantity(state["heart_rate"].value / 12.0, "L/min", FLOW)
        },
        priority=priority,
    )


def test_multirate_scheduler_runs_fast_and_slow_processes_deterministically():
    scheduler = _scheduler()
    scheduler.add_process(_neural_process(0.1))
    scheduler.add_process(_cardiac_process(1.0))
    result = scheduler.run(_initial(), duration_s=2.0)
    assert result["execution_count"] == 24
    assert result["event_count"] == 21
    assert result["final_state"]["heart_rate"]["value"] == 72.0
    assert result["final_state"]["cardiac_output"]["value"] == 6.0


def test_processes_at_same_time_read_one_snapshot_and_commit_together():
    scheduler = _scheduler()
    scheduler.add_process(_neural_process(1.0))
    scheduler.add_process(_cardiac_process(1.0))
    result = scheduler.run(_initial(), duration_s=0.0)
    event = result["events"][0]
    assert event["commit_policy"] == "simultaneous_snapshot_then_atomic_update"
    outputs = {p["process_id"]: p["writes"] for p in event["processes"]}
    assert outputs["cardiac_response"]["cardiac_output"]["value"] == 5.0
    assert outputs["neural_rate"]["heart_rate"]["value"] == 72.0


def test_scheduler_rejects_invalid_process_interval_phase_and_owner():
    scheduler = _scheduler()
    with pytest.raises(ValueError, match="interval"):
        scheduler.add_process(_neural_process(0.0))
    bad_phase = ScheduledProcess(
        "bad_phase", "nervous", 1.0, 1.0, (), ("heart_rate",),
        lambda t, s: {"heart_rate": Quantity(70, "bpm", FREQUENCY)},
    )
    with pytest.raises(ValueError, match="phase"):
        scheduler.add_process(bad_phase)
    bad_owner = ScheduledProcess(
        "bad_owner", "endocrine", 1.0, 0.0, ("heart_rate",), ("plasma_cortisol",),
        lambda t, s: {"plasma_cortisol": Quantity(1, "mol/L", FREQUENCY)},
    )
    with pytest.raises(ValueError, match="does not own"):
        scheduler.add_process(bad_owner)


def test_scheduler_rejects_duplicate_processes_and_multiple_writers():
    scheduler = _scheduler()
    process = _neural_process()
    scheduler.add_process(process)
    with pytest.raises(ValueError, match="Duplicate process"):
        scheduler.add_process(process)
    second_writer = ScheduledProcess(
        "cardiac_heart_rate", "cardiovascular", 1.0, 0.0, (),
        ("heart_rate",),
        lambda t, s: {"heart_rate": Quantity(65, "bpm", FREQUENCY)},
    )
    with pytest.raises(ValueError, match="Multiple writers"):
        scheduler.add_process(second_writer)


def test_scheduler_rejects_missing_inputs_undeclared_outputs_and_wrong_dimensions():
    scheduler = _scheduler()
    scheduler.add_process(_cardiac_process())
    with pytest.raises(ValueError, match="missing input state"):
        scheduler.run({}, duration_s=0.0)

    undeclared = _scheduler()
    undeclared.add_process(ScheduledProcess(
        "bad_output", "cardiovascular", 1.0, 0.0, (),
        ("cardiac_output",),
        lambda t, s: {"heart_rate": Quantity(60, "bpm", FREQUENCY)},
    ))
    with pytest.raises(ValueError, match="undeclared variables"):
        undeclared.run(_initial(), duration_s=0.0)

    wrong_dimension = _scheduler()
    wrong_dimension.add_process(ScheduledProcess(
        "wrong_dimension", "cardiovascular", 1.0, 0.0, (),
        ("cardiac_output",),
        lambda t, s: {"cardiac_output": Quantity(1, "kg", MASS)},
    ))
    with pytest.raises(ValueError, match="dimension mismatch"):
        wrong_dimension.run(_initial(), duration_s=0.0)


def test_scheduler_enforces_event_limit_and_rejects_unknown_initial_variables():
    scheduler = _scheduler()
    scheduler.add_process(_neural_process(0.1))
    with pytest.raises(RuntimeError, match="max_events"):
        scheduler.run(_initial(), duration_s=1.0, max_events=2)
    with pytest.raises(ValueError, match="Unknown initial state variable"):
        scheduler.run({"not_real": Quantity(1, "kg", MASS)}, duration_s=0.0)
