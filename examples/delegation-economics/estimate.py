"""Estimate released team capacity for an Agent pilot; this is not cash savings."""
from dataclasses import dataclass
from typing import Dict, Union


@dataclass(frozen=True)
class Pilot:
    eligible_tasks: int
    attempted_tasks: int
    accepted_tasks: int
    manual_minutes_per_task: float
    review_minutes_per_attempt: float
    rework_tasks: int
    rework_minutes_per_task: float
    weekly_operations_hours: float
    weekly_run_cost: float
    setup_cost: float
    amortization_weeks: int
    loaded_hourly_cost: float


def estimate_capacity(pilot: Pilot) -> Dict[str, Union[float, int]]:
    if not (0 <= pilot.accepted_tasks <= pilot.attempted_tasks <= pilot.eligible_tasks):
        raise ValueError("必须满足 accepted ≤ attempted ≤ eligible")
    if not (0 <= pilot.rework_tasks <= pilot.attempted_tasks):
        raise ValueError("返工任务数不能超过尝试任务数")
    nonnegative = (
        pilot.manual_minutes_per_task,
        pilot.review_minutes_per_attempt,
        pilot.rework_minutes_per_task,
        pilot.weekly_operations_hours,
        pilot.weekly_run_cost,
        pilot.setup_cost,
        pilot.loaded_hourly_cost,
    )
    if any(value < 0 for value in nonnegative) or pilot.amortization_weeks <= 0:
        raise ValueError("成本、时间不能为负，摊销周数必须大于 0")
    if pilot.loaded_hourly_cost == 0:
        raise ValueError("完全成本时薪必须大于 0")

    baseline_hours = pilot.accepted_tasks * pilot.manual_minutes_per_task / 60
    review_hours = pilot.attempted_tasks * pilot.review_minutes_per_attempt / 60
    rework_hours = pilot.rework_tasks * pilot.rework_minutes_per_task / 60
    setup_hours = pilot.setup_cost / pilot.amortization_weeks / pilot.loaded_hourly_cost
    net_hours = baseline_hours - review_hours - rework_hours - pilot.weekly_operations_hours - setup_hours
    capacity_value = net_hours * pilot.loaded_hourly_cost - pilot.weekly_run_cost
    return {
        "attempted_tasks": pilot.attempted_tasks,
        "accepted_tasks": pilot.accepted_tasks,
        "baseline_hours_replaced": baseline_hours,
        "review_hours": review_hours,
        "rework_hours": rework_hours,
        "setup_hours_per_week": setup_hours,
        "net_capacity_hours": net_hours,
        "capacity_value_not_cash_savings": capacity_value,
    }


def example_pilot() -> Pilot:
    return Pilot(
        eligible_tasks=500,
        attempted_tasks=350,
        accepted_tasks=315,
        manual_minutes_per_task=12,
        review_minutes_per_attempt=3,
        rework_tasks=35,
        rework_minutes_per_task=6,
        weekly_operations_hours=2,
        weekly_run_cost=1000,
        setup_cost=8000,
        amortization_weeks=8,
        loaded_hourly_cost=120,
    )


if __name__ == "__main__":
    for name, value in estimate_capacity(example_pilot()).items():
        print(f"{name}: {value:.2f}" if isinstance(value, float) else f"{name}: {value}")
