"""Deterministic policy primitives for persistent motivation and resource-aware work."""
from dataclasses import dataclass
from enum import StrEnum
from math import isfinite


class Motivation(StrEnum):
    KNOWLEDGE_ACQUISITION = "knowledge_acquisition"
    KNOWLEDGE_RETENTION = "knowledge_retention"
    UNDERSTANDING = "understanding"
    TASK_SUCCESS = "task_success"
    CAPABILITY_IMPROVEMENT = "capability_improvement"


@dataclass(frozen=True)
class ResourceSnapshot:
    """Unknown readings remain None; they are never interpreted as healthy."""
    cpu_percent: float | None = None
    available_ram_mb: int | None = None
    swap_in_per_sec: float | None = None
    disk_wait_percent: float | None = None
    ollama_busy: bool | None = None
    minecraft_tps: float | None = None
    minecraft_mspt: float | None = None
    critical_service_latency_ms: float | None = None

    def __post_init__(self):
        for value in (self.cpu_percent, self.swap_in_per_sec, self.disk_wait_percent,
                      self.minecraft_tps, self.minecraft_mspt, self.critical_service_latency_ms):
            if value is not None and (not isfinite(value) or value < 0):
                raise ValueError("resource metrics must be finite and non-negative")
        if self.available_ram_mb is not None and self.available_ram_mb < 0:
            raise ValueError("available RAM must be non-negative")


def permit_background(snapshot: ResourceSnapshot, *, minimum_ram_mb=768,
                      cpu_limit_percent=80, minecraft_tps_floor=18.0,
                      service_latency_limit_ms=1500):
    """Fail closed when required signals are missing or pressure is detected."""
    if snapshot.available_ram_mb is None or snapshot.cpu_percent is None:
        return False, "resource_signal_unknown"
    if snapshot.available_ram_mb < minimum_ram_mb or snapshot.cpu_percent >= cpu_limit_percent:
        return False, "host_pressure"
    if snapshot.swap_in_per_sec is not None and snapshot.swap_in_per_sec > 0:
        return False, "swap_pressure"
    if snapshot.disk_wait_percent is not None and snapshot.disk_wait_percent >= 20:
        return False, "io_pressure"
    if snapshot.ollama_busy is True:
        return False, "ollama_busy"
    if snapshot.minecraft_tps is not None and snapshot.minecraft_tps < minecraft_tps_floor:
        return False, "minecraft_pressure"
    if snapshot.critical_service_latency_ms is not None and snapshot.critical_service_latency_ms >= service_latency_limit_ms:
        return False, "critical_service_pressure"
    return True, "ok"


def reward_event(event_type: str, *, independently_verified=False, user_granted=False):
    """Only externally evidenced events earn points; model self-ratings do not."""
    if event_type == "knowledge_granted" and user_granted:
        return {Motivation.KNOWLEDGE_ACQUISITION: 1}
    if not independently_verified:
        return {}
    mapping = {
        "task_completed": {Motivation.TASK_SUCCESS: 1},
        "knowledge_verified": {Motivation.KNOWLEDGE_ACQUISITION: 1, Motivation.UNDERSTANDING: 1},
        "skill_test_passed": {Motivation.CAPABILITY_IMPROVEMENT: 1},
        "knowledge_relinked": {Motivation.UNDERSTANDING: 1},
    }
    return mapping.get(event_type, {})


def choose_ucb1(rows, *, total_attempts=None, exploration=1.414):
    """Small deterministic UCB1 policy for persisted strategy statistics."""
    candidates = list(rows)
    if not candidates:
        return None
    for row in candidates:
        if row["attempts"] == 0:
            return row["strategy"]
    total = total_attempts if total_attempts is not None else sum(r["attempts"] for r in candidates)
    return max(candidates, key=lambda r: r["successes"] / r["attempts"] + exploration *
               (total ** .5 / r["attempts"]) ** .5)["strategy"]
