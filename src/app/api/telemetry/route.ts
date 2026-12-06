import { NextResponse } from "next/server";
import { addReading, getTelemetrySummary } from "@/lib/telemetry";

export async function GET() {
  return NextResponse.json(getTelemetrySummary());
}

export async function POST(request: Request) {
  const body = await request.json();
  const summary = addReading({
    timestamp: String(body?.timestamp ?? new Date().toISOString().slice(0, 10)),
    facility: String(body?.facility ?? "JKT-HQ"),
    gridElectricityKwh: Number(body?.gridElectricityKwh ?? 0),
    dieselLiter: Number(body?.dieselLiter ?? 0),
    freightTonKm: Number(body?.freightTonKm ?? 0),
    cloudComputeKwh: Number(body?.cloudComputeKwh ?? 0),
  });
  return NextResponse.json(summary, { status: 201 });
}
