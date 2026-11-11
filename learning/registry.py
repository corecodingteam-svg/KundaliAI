"""MLflow logging for every training run (data snapshot hash, parameters,
metrics, baseline comparison). If the tracking server is unreachable the
run is still recorded in the database (``mlflow_run_id`` empty) and a
warning is logged: learning never blocks on MLflow."""

from __future__ import annotations

import hashlib
import json
import logging
import math
from collections.abc import Mapping
from typing import Any

logger = logging.getLogger(__name__)
EXPERIMENT = "kundali-learning"


def model_id(name: str, as_of: str, payload: Mapping[str, Any]) -> str:
    digest = hashlib.sha256(
        json.dumps(payload, sort_keys=True, default=str, separators=(",", ":")).encode()
    ).hexdigest()[:8]
    return f"{name}-{as_of.replace('-', '')}-{digest}"


def flat_metrics(prefix: str, values: Mapping[str, Any]) -> dict[str, float]:
    """Numeric leaves of a nested dict as ``prefix.a.b`` (MLflow metrics)."""
    out: dict[str, float] = {}
    for k, v in values.items():
        key = f"{prefix}.{k}" if prefix else str(k)
        if isinstance(v, Mapping):
            out |= flat_metrics(key, v)
        elif isinstance(v, bool) or (isinstance(v, int | float) and not math.isnan(v)):
            out[key] = float(v)
    return out


def log_run(
    tracking_uri: str | None,
    run_name: str,
    *,
    params: Mapping[str, Any],
    metrics: Mapping[str, float],
    tags: Mapping[str, str],
    artifacts: Mapping[str, Any],
) -> str | None:
    """Log one run; returns the MLflow run id (None if MLflow failed)."""
    try:
        import mlflow

        if tracking_uri:
            mlflow.set_tracking_uri(tracking_uri)
        mlflow.set_experiment(EXPERIMENT)
        with mlflow.start_run(run_name=run_name) as run:
            mlflow.log_params({k: str(v)[:500] for k, v in params.items()})
            for k, v in metrics.items():
                mlflow.log_metric(k.replace(":", "_"), v)
            mlflow.set_tags(dict(tags))
            for name, value in artifacts.items():
                if isinstance(value, str):
                    mlflow.log_text(value, name)
                else:
                    mlflow.log_dict(value, name)
            return str(run.info.run_id)
    except Exception as exc:  # tracking server down / misconfigured
        logger.warning(
            "MLflow logging failed (%s); run kept in the database only", type(exc).__name__
        )
        return None
