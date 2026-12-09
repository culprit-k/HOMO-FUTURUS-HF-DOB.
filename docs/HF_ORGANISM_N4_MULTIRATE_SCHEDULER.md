# HF-ORGANISM N4 — Deterministic multi-rate scheduler

## Purpose

Different physiological processes evolve on different characteristic time scales. The scheduler provides deterministic orchestration infrastructure for independently implemented subsystem components.

Implemented in `backend/organism/scheduler.py`. It is currently a Python application interface; no public endpoint accepts executable process functions.

## Process contract

Each process declares:
- Stable process ID and owning organ system.
- Positive interval and phase in seconds.
- Variables it reads and writes.
- Deterministic priority for event ordering.
- A trusted application callback receiving simulation time and a read-only state snapshot.

The scheduler verifies that the owning system is registered and owns every declared variable. It enforces a single writer per variable, checks units/dimensions and bounds total executions.

## Simultaneous update semantics

At a timestamp, all due processes read the same immutable pre-update snapshot. Their outputs are validated, then committed together. A process due at the same timestamp cannot observe another process's just-computed output until a later event. This avoids hidden order-dependent partial updates, but it introduces an explicit one-event coupling lag.

Processes are ordered by priority and process ID for reproducible logs. This ordering does not imply biological causality.

## Validation

Synthetic tests exercise a fast 0.1-second process and a slower 1-second process, simultaneous snapshot semantics, deterministic event ordering, variable ownership, single-writer conflicts, unknown inputs, undeclared outputs, dimension mismatches and event limits.

## Limitations

This is not an ODE solver or validated physiological model. It does not implement adaptive time stepping, interpolation, event queues, delay differential equations, stiffness detection, simultaneous algebraic equation solving, conservation enforcement or stability analysis. The temporal policy labels in N3 coupling contracts are not yet executed by this scheduler.

## Next work

Implement explicit interpolation and stale-data policies for multi-rate inputs, then build synthetic analytic coupled-system benchmarks. Only after those pass should independently validated organ-specific equations be connected.
