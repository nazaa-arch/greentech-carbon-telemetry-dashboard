"use client";

import React, { useEffect, useState } from "react";
import type { TelemetrySummary } from "@/lib/telemetry";

export default function CarbonDashboardPage() {
  const [summary, setSummary] = useState<TelemetrySummary | null>(null);
  const [facility, setFacility] = useState("JKT-HQ");
  const [kwh, setKwh] = useState("130");
  const [diesel, setDiesel] = useState("8");
  const [freight, setFreight] = useState("180");

  async function refresh() {
    const res = await fetch("/api/telemetry");
    setSummary(await res.json());
  }

  useEffect(() => {
    refresh();
  }, []);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    await fetch("/api/telemetry", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        timestamp: new Date().toISOString().slice(0, 10),
        facility,
        gridElectricityKwh: Number(kwh),
        dieselLiter: Number(diesel),
        freightTonKm: Number(freight),
        cloudComputeKwh: 25,
      }),
    });
    await refresh();
  }

  return (
    <main style={{ maxWidth: 960, margin: "0 auto", padding: "32px 20px" }}>
      <h1 style={{ marginTop: 0 }}>Green-Tech &amp; Carbon Telemetry Dashboard</h1>
      <p style={{ color: "#93c5b4" }}>
        Real-time Scope 1-3 emissions tracking (kgCO2e) with z-score energy spike anomaly detection.
      </p>

      {summary && (
        <section style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 12, marginBottom: 24 }}>
          <div style={{ padding: 16, borderRadius: 10, background: "#0f2722" }}>
            <div style={{ fontSize: 12, color: "#93c5b4" }}>Scope 1 (Fuel)</div>
            <div style={{ fontSize: 22, fontWeight: 700 }}>{summary.scope1Kg} kgCO2e</div>
          </div>
          <div style={{ padding: 16, borderRadius: 10, background: "#0f2722" }}>
            <div style={{ fontSize: 12, color: "#93c5b4" }}>Scope 2 (Grid)</div>
            <div style={{ fontSize: 22, fontWeight: 700 }}>{summary.scope2Kg} kgCO2e</div>
          </div>
          <div style={{ padding: 16, borderRadius: 10, background: "#0f2722" }}>
            <div style={{ fontSize: 12, color: "#93c5b4" }}>Scope 3 (Logistics/Cloud)</div>
            <div style={{ fontSize: 22, fontWeight: 700 }}>{summary.scope3Kg} kgCO2e</div>
          </div>
          <div style={{ padding: 16, borderRadius: 10, background: "#12382f" }}>
            <div style={{ fontSize: 12, color: "#93c5b4" }}>Total Footprint</div>
            <div style={{ fontSize: 22, fontWeight: 700 }}>{summary.totalKg} kgCO2e</div>
          </div>
        </section>
      )}

      <form
        onSubmit={handleSubmit}
        style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr) auto", gap: 10, marginBottom: 24 }}
      >
        <input value={facility} onChange={(e) => setFacility(e.target.value)} placeholder="Facility" />
        <input value={kwh} onChange={(e) => setKwh(e.target.value)} type="number" placeholder="Grid kWh" />
        <input value={diesel} onChange={(e) => setDiesel(e.target.value)} type="number" placeholder="Diesel L" />
        <input value={freight} onChange={(e) => setFreight(e.target.value)} type="number" placeholder="Freight ton-km" />
        <button type="submit" style={{ padding: "8px 14px", cursor: "pointer" }}>
          Log Reading
        </button>
      </form>

      {summary && (
        <section>
          <h2>Detected Energy Anomalies ({summary.anomalies.length})</h2>
          {summary.anomalies.length === 0 ? (
            <p style={{ color: "#93c5b4" }}>No z-score spikes detected.</p>
          ) : (
            summary.anomalies.map((a) => (
              <div key={`${a.timestamp}-${a.facility}`} style={{ padding: 12, borderRadius: 8, background: "#3b1d1d", marginBottom: 8 }}>
                <strong>ALERT:</strong> {a.facility} on {a.timestamp} &mdash; {a.kwh} kWh (z-score {a.zScore})
              </div>
            ))
          )}
        </section>
      )}
    </main>
  );
}
