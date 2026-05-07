"""Prefect demo flow for the housing price system."""

from __future__ import annotations

from datetime import datetime


try:
    from prefect import flow, task
except ImportError as exc:  # pragma: no cover - helpful local message
    raise SystemExit("prefect is required to run this demo flow.") from exc


@task
def validate_source_plan() -> dict[str, str]:
    return {
        "city": "西安",
        "data": "communities + transactions + city_yearly_stats",
        "status": "ready_for_ingestion",
    }


@task
def plan_geocode_batch(limit: int) -> str:
    return f"Plan geocode batch for at most {limit} communities with missing coordinates."


@task
def plan_training_job() -> str:
    return "Plan L3 Xi'an baseline training after feature table is generated."


@flow(name="housing-demo-experience-flow")
def demo_experience_flow(limit: int = 20) -> dict[str, str]:
    source_plan = validate_source_plan()
    geocode_plan = plan_geocode_batch(limit)
    training_plan = plan_training_job()
    return {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "source_plan": str(source_plan),
        "geocode_plan": geocode_plan,
        "training_plan": training_plan,
    }


if __name__ == "__main__":
    print(demo_experience_flow())

