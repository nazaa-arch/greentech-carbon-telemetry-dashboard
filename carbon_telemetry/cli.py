"""CLI entry point for Green-Tech & Carbon Telemetry analytics."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from .analytics import detect_energy_anomalies, evaluate_reduction_target
from .calculator import TelemetryPoint, calculate_scope_emissions


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="carbon-telemetry",
        description="Scope 1-3 Carbon Telemetry Calculator, Anomaly Detector & Forecaster CLI",
    )
    parser.add_argument("--input", required=True, help="Path to JSON telemetry readings")
    parser.add_argument("--baseline-kg", type=float, default=1500.0, help="Baseline emissions (kgCO2e)")
    parser.add_argument("--target-reduction-pct", type=float, default=20.0, help="Target reduction %")
    parser.add_argument("--z-threshold", type=float, default=2.0, help="Z-score anomaly threshold")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    raw = json.loads(Path(args.input).read_text(encoding="utf-8"))
    points = [TelemetryPoint(**item) for item in raw]

    breakdown = calculate_scope_emissions(points)
    anomalies = detect_energy_anomalies(points, z_threshold=args.z_threshold)
    forecast = evaluate_reduction_target(
        baseline_kg_co2e=args.baseline_kg,
        current_kg_co2e=breakdown.total_kg_co2e,
        target_reduction_pct=args.target_reduction_pct,
    )
    report = {
        "scope_breakdown": breakdown.to_dict(),
        "anomalies": [a.to_dict() for a in anomalies],
        "target_forecast": forecast.to_dict(),
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
