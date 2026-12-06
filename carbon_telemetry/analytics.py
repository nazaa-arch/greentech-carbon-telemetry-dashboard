"""Z-score energy spike anomaly detection and carbon reduction forecasting."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Sequence

from .calculator import TelemetryPoint


@dataclass
class AnomalyEvent:
    timestamp: str
    facility: str
    grid_electricity_kwh: float
    z_score: float
    severity: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class TargetForecast:
    baseline_kg_co2e: float
    current_kg_co2e: float
    target_kg_co2e: float
    achieved_reduction_pct: float
    target_reduction_pct: float
    gap_to_target_kg_co2e: float
    on_track: bool
    projected_next_period_kg_co2e: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def detect_energy_anomalies(
    points: Sequence[TelemetryPoint],
    z_threshold: float = 2.0,
) -> List[AnomalyEvent]:
    """Detect electricity usage spikes using population z-score."""
    if len(points) < 3:
        return []
    values = [p.grid_electricity_kwh for p in points]
    mean = sum(values) / len(values)
    variance = sum((v - mean) ** 2 for v in values) / len(values)
    std = math.sqrt(variance)
    if std == 0.0:
        return []

    anomalies: List[AnomalyEvent] = []
    for p in points:
        z = (p.grid_electricity_kwh - mean) / std
        if z >= z_threshold:
            severity = "critical" if z >= (z_threshold + 1.0) else "warning"
            anomalies.append(
                AnomalyEvent(
                    timestamp=p.timestamp,
                    facility=p.facility,
                    grid_electricity_kwh=p.grid_electricity_kwh,
                    z_score=round(z, 3),
                    severity=severity,
                )
            )
    return anomalies


def evaluate_reduction_target(
    baseline_kg_co2e: float,
    current_kg_co2e: float,
    target_reduction_pct: float = 20.0,
    monthly_efficiency_gain_pct: float = 3.0,
) -> TargetForecast:
    if baseline_kg_co2e <= 0:
        raise ValueError("baseline_kg_co2e must be positive.")
    target_kg = baseline_kg_co2e * (1.0 - target_reduction_pct / 100.0)
    achieved_pct = ((baseline_kg_co2e - current_kg_co2e) / baseline_kg_co2e) * 100.0
    gap = current_kg_co2e - target_kg
    projected_next = current_kg_co2e * (1.0 - monthly_efficiency_gain_pct / 100.0)

    return TargetForecast(
        baseline_kg_co2e=round(baseline_kg_co2e, 3),
        current_kg_co2e=round(current_kg_co2e, 3),
        target_kg_co2e=round(target_kg, 3),
        achieved_reduction_pct=round(achieved_pct, 2),
        target_reduction_pct=round(target_reduction_pct, 2),
        gap_to_target_kg_co2e=round(gap, 3),
        on_track=current_kg_co2e <= target_kg,
        projected_next_period_kg_co2e=round(projected_next, 3),
    )
