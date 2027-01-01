from __future__ import annotations

from .models import SwarmTask


def build_waves(tasks: list[SwarmTask]) -> list[list[SwarmTask]]:
    """Groups tasks into topological execution waves; raises ValueError on cycles."""
    by_id = {t.id: t for t in tasks}
    for task in tasks:
        for dep in task.depends_on:
            if dep not in by_id:
                raise ValueError(f"Task '{task.id}' depends on unknown task '{dep}'")

    remaining = {t.id for t in tasks}
    completed: set[str] = set()
    waves: list[list[SwarmTask]] = []

    while remaining:
        ready = [by_id[tid] for tid in remaining if all(d in completed for d in by_id[tid].depends_on)]
        if not ready:
            raise ValueError(f"Cycle detected in swarm tasks: {sorted(remaining)}")
        ready.sort(key=lambda t: t.id)
        for t in ready:
            remaining.remove(t.id)
            completed.add(t.id)
        waves.append(ready)

    return waves
