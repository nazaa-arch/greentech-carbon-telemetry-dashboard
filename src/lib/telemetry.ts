export interface TelemetryReading {
  timestamp: string;
  facility: string;
  gridElectricityKwh: number;
  dieselLiter: number;
  freightTonKm: number;
  cloudComputeKwh: number;
}

export interface TelemetrySummary {
  scope1Kg: number;
  scope2Kg: number;
  scope3Kg: number;
  totalKg: number;
  anomalies: Array<{ timestamp: string; facility: string; kwh: number; zScore: number }>;
  readings: TelemetryReading[];
}

const readings: TelemetryReading[] = [
  { timestamp: "2026-12-01", facility: "JKT-HQ", gridElectricityKwh: 120, dieselLiter: 10, freightTonKm: 200, cloudComputeKwh: 25 },
  { timestamp: "2026-12-02", facility: "JKT-HQ", gridElectricityKwh: 124, dieselLiter: 8, freightTonKm: 180, cloudComputeKwh: 24 },
  { timestamp: "2026-12-03", facility: "JKT-HQ", gridElectricityKwh: 118, dieselLiter: 9, freightTonKm: 190, cloudComputeKwh: 26 },
  { timestamp: "2026-12-04", facility: "JKT-HQ", gridElectricityKwh: 122, dieselLiter: 7, freightTonKm: 175, cloudComputeKwh: 23 },
  { timestamp: "2026-12-05", facility: "JKT-HQ", gridElectricityKwh: 121, dieselLiter: 8, freightTonKm: 160, cloudComputeKwh: 22 },
  { timestamp: "2026-12-06", facility: "JKT-HQ", gridElectricityKwh: 340, dieselLiter: 15, freightTonKm: 210, cloudComputeKwh: 30 },
];

export function addReading(reading: TelemetryReading): TelemetrySummary {
  readings.push(reading);
  return getTelemetrySummary();
}

export function getTelemetrySummary(): TelemetrySummary {
  let scope1 = 0;
  let scope2 = 0;
  let scope3 = 0;

  for (const r of readings) {
    scope1 += r.dieselLiter * 2.68;
    scope2 += r.gridElectricityKwh * 0.78;
    scope3 += r.freightTonKm * 0.105 + r.cloudComputeKwh * 0.35;
  }

  const values = readings.map((r) => r.gridElectricityKwh);
  const mean = values.reduce((a, b) => a + b, 0) / Math.max(1, values.length);
  const std = Math.sqrt(values.reduce((acc, v) => acc + (v - mean) ** 2, 0) / Math.max(1, values.length));

  const anomalies =
    std > 0
      ? readings
          .map((r) => ({
            timestamp: r.timestamp,
            facility: r.facility,
            kwh: r.gridElectricityKwh,
            zScore: Number(((r.gridElectricityKwh - mean) / std).toFixed(2)),
          }))
          .filter((a) => a.zScore >= 2.0)
      : [];

  return {
    scope1Kg: Number(scope1.toFixed(2)),
    scope2Kg: Number(scope2.toFixed(2)),
    scope3Kg: Number(scope3.toFixed(2)),
    totalKg: Number((scope1 + scope2 + scope3).toFixed(2)),
    anomalies,
    readings: [...readings],
  };
}
