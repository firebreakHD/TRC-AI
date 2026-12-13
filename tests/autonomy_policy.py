"""Fast deterministic checks for TAU policy primitives (no external services)."""
from trc.intelligence.autonomy import ResourceSnapshot, choose_ucb1, permit_background, reward_event


def run():
    assert permit_background(ResourceSnapshot())[0] is False
    assert permit_background(ResourceSnapshot(cpu_percent=10, available_ram_mb=2048))[0] is True
    assert permit_background(ResourceSnapshot(cpu_percent=10, available_ram_mb=2048,
                                               ollama_busy=True))[1] == "ollama_busy"
    assert permit_background(ResourceSnapshot(cpu_percent=10, available_ram_mb=2048,
                                               minecraft_tps=16))[1] == "minecraft_pressure"
    assert reward_event("task_completed", independently_verified=False) == {}
    assert reward_event("task_completed", independently_verified=True)
    assert reward_event("knowledge_granted", user_granted=True)
    assert choose_ucb1([{"strategy": "a", "attempts": 0, "successes": 0},
                        {"strategy": "b", "attempts": 1, "successes": 1}]) == "a"
    assert choose_ucb1([]) is None
    print("TAU autonomy policy checks passed")


if __name__ == "__main__":
    run()
