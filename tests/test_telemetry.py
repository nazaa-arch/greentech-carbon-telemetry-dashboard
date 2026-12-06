"""Unit tests for Green-Tech & Carbon Telemetry Dashboard."""

import io
import json
import unittest
from contextlib import redirect_stdout

from carbon_telemetry.analytics import detect_energy_anomalies, evaluate_reduction_target
from carbon_telemetry.calculator import TelemetryPoint, calculate_scope_emissions
from carbon_telemetry.cli import main as cli_main


class TestCarbonTelemetry(unittest.TestCase):
    def test_scope_1_2_3_calculation(self) -> None:
        pts = [
            TelemetryPoint(
                timestamp="2026-12-01T00:00:00Z",
                facility="JKT-01",
                grid_electricity_kwh=100.0,  # 78.0 kg
                diesel_liter=10.0,  # 26.8 kg
                freight_ton_km=100.0,  # 10.5 kg
                cloud_compute_kwh=20.0,  # 7.0 kg
            )
        ]
        res = calculate_scope_emissions(pts)
        self.assertAlmostEqual(res.scope1_kg_co2e, 26.8)
        self.assertAlmostEqual(res.scope2_kg_co2e, 78.0)
        self.assertAlmostEqual(res.scope3_kg_co2e, 17.5)
        self.assertAlmostEqual(res.total_kg_co2e, 122.3)
        self.assertAlmostEqual(res.total_kwh, 120.0)

    def test_z_score_energy_spike_anomaly_detection(self) -> None:
        pts = [
            TelemetryPoint("t1", "HQ", grid_electricity_kwh=100),
            TelemetryPoint("t2", "HQ", grid_electricity_kwh=102),
            TelemetryPoint("t3", "HQ", grid_electricity_kwh=99),
            TelemetryPoint("t4", "HQ", grid_electricity_kwh=101),
            TelemetryPoint("t5", "HQ", grid_electricity_kwh=100),
            TelemetryPoint("t6", "HQ", grid_electricity_kwh=450),
        ]
        anomalies = detect_energy_anomalies(pts, z_threshold=2.0)
        self.assertEqual(len(anomalies), 1)
        self.assertEqual(anomalies[0].timestamp, "t6")
        self.assertGreaterEqual(anomalies[0].z_score, 2.0)

    def test_no_anomalies_when_usage_is_flat(self) -> None:
        pts = [TelemetryPoint(f"t{i}", "HQ", grid_electricity_kwh=100) for i in range(5)]
        self.assertEqual(detect_energy_anomalies(pts), [])

    def test_reduction_target_on_track_and_off_track(self) -> None:
        on_track = evaluate_reduction_target(baseline_kg_co2e=1000.0, current_kg_co2e=750.0, target_reduction_pct=20.0)
        self.assertTrue(on_track.on_track)
        self.assertAlmostEqual(on_track.achieved_reduction_pct, 25.0)
        self.assertLess(on_track.projected_next_period_kg_co2e, 750.0)

        off_track = evaluate_reduction_target(baseline_kg_co2e=1000.0, current_kg_co2e=900.0, target_reduction_pct=20.0)
        self.assertFalse(off_track.on_track)
        self.assertAlmostEqual(off_track.gap_to_target_kg_co2e, 100.0)

    def test_invalid_baseline_raises(self) -> None:
        with self.assertRaises(ValueError):
            evaluate_reduction_target(baseline_kg_co2e=0.0, current_kg_co2e=100.0)

    def test_cli_outputs_full_telemetry_report(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli_main(
                [
                    "--input",
                    "sample_data/telemetry.json",
                    "--baseline-kg",
                    "1200",
                    "--target-reduction-pct",
                    "20",
                    "--z-threshold",
                    "2.0",
                ]
            )
        self.assertEqual(rc, 0)
        report = json.loads(buf.getvalue())
        self.assertIn("scope_breakdown", report)
        self.assertEqual(len(report["anomalies"]), 1)
        self.assertEqual(report["anomalies"][0]["timestamp"], "2026-12-06T08:00:00Z")


if __name__ == "__main__":
    unittest.main()
