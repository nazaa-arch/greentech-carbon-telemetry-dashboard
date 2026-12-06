"""Scope 1, 2, and 3 GHG emission factor calculator (kgCO2e)."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, Sequence

# Emission factors in kgCO2e per unit (DEFRA / Indonesia grid average approximations)
EMISSION_FACTORS: Dict[str, float] = {
    # Scope 1: Direct combustion
    "diesel_liter": 2.68,
    "gasoline_liter": 2.31,
    "natural_gas_m3": 2.02,
    # Scope 2: Purchased electricity (Indonesia Java-Bali grid average ~0.78 kgCO2e/kWh)
    "grid_electricity_kwh": 0.78,
    # Scope 3: Logistics & value chain
    "freight_ton_km": 0.105,
    "business_flight_km": 0.155,
    "cloud_compute_kwh": 0.35,
}


@dataclass
class TelemetryPoint:
    timestamp: str
    facility: str
    grid_electricity_kwh: float = 0.0
    diesel_liter: float = 0.0
    gasoline_liter: float = 0.0
    natural_gas_m3: float = 0.0
    freight_ton_km: float = 0.0
    business_flight_km: float = 0.0
    cloud_compute_kwh: float = 0.0


@dataclass
class ScopeBreakdown:
    scope1_kg_co2e: float
    scope2_kg_co2e: float
    scope3_kg_co2e: float
    total_kg_co2e: float
    total_kwh: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def calculate_scope_emissions(points: Sequence[TelemetryPoint]) -> ScopeBreakdown:
    scope1 = 0.0
    scope2 = 0.0
    scope3 = 0.0
    total_kwh = 0.0

    for p in points:
        scope1 += (
            p.diesel_liter * EMISSION_FACTORS["diesel_liter"]
            + p.gasoline_liter * EMISSION_FACTORS["gasoline_liter"]
            + p.natural_gas_m3 * EMISSION_FACTORS["natural_gas_m3"]
        )
        scope2 += p.grid_electricity_kwh * EMISSION_FACTORS["grid_electricity_kwh"]
        scope3 += (
            p.freight_ton_km * EMISSION_FACTORS["freight_ton_km"]
            + p.business_flight_km * EMISSION_FACTORS["business_flight_km"]
            + p.cloud_compute_kwh * EMISSION_FACTORS["cloud_compute_kwh"]
        )
        total_kwh += p.grid_electricity_kwh + p.cloud_compute_kwh

    total = scope1 + scope2 + scope3
    return ScopeBreakdown(
        scope1_kg_co2e=round(scope1, 3),
        scope2_kg_co2e=round(scope2, 3),
        scope3_kg_co2e=round(scope3, 3),
        total_kg_co2e=round(total, 3),
        total_kwh=round(total_kwh, 3),
    )
