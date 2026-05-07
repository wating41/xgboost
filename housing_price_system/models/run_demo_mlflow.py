"""Create a small MLflow run so the Web UI has something to inspect."""

from __future__ import annotations

import argparse
import json
import math
import os
import tempfile
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Log a demo housing model run to MLflow.")
    parser.add_argument("--tracking-uri", default=os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5001"))
    parser.add_argument("--experiment-name", default="housing_xian_l3_demo")
    return parser


def main() -> None:
    try:
        import mlflow
    except ImportError as exc:
        raise SystemExit("mlflow is required. Install it locally or run this after adding project dependencies.") from exc

    args = build_parser().parse_args()
    mlflow.set_tracking_uri(args.tracking_uri)
    mlflow.set_experiment(args.experiment_name)

    with mlflow.start_run(run_name="xian_l3_xgboost_baseline_demo"):
        mlflow.set_tags(
            {
                "city": "西安",
                "city_id": "610100",
                "model_level": "L3",
                "target": "deal_unit_price",
                "status": "demo",
            }
        )
        params = {
            "model_family": "xgboost",
            "max_depth": 5,
            "learning_rate": 0.03,
            "n_estimators": 800,
            "target_transform": "log1p",
            "features": "house+community_anchor+poi+population_inflow",
        }
        metrics = {
            "mae": 2480.0,
            "mape": 0.096,
            "r2": 0.881,
            "within_5pct_rate": 0.43,
            "within_10pct_rate": 0.71,
            "rmse": math.sqrt(2480.0 * 2480.0 * 1.45),
        }
        mlflow.log_params(params)
        mlflow.log_metrics(metrics)

        summary = {
            "purpose": "Demo run for the housing price system web stack.",
            "next_step": "Replace this run with real training after feature table is ready.",
            "validation_city": "陕西省西安市",
            "population_inflow_features": [
                "resident_population_delta",
                "estimated_net_inflow",
                "estimated_net_inflow_rate",
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            artifact = Path(tmp) / "demo_model_summary.json"
            artifact.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
            mlflow.log_artifact(str(artifact), artifact_path="reports")

        run = mlflow.active_run()
        print(f"logged demo run: {run.info.run_id}")
        print(f"tracking uri: {args.tracking_uri}")


if __name__ == "__main__":
    main()

