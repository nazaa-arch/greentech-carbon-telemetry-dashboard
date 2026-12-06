import type { Metadata } from "next";
import React from "react";

export const metadata: Metadata = {
  title: "Green-Tech & Carbon Telemetry Dashboard",
  description: "Monitor Scope 1-3 GHG emissions, energy anomalies, and carbon reduction targets.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body style={{ fontFamily: "system-ui, sans-serif", margin: 0, background: "#071512", color: "#e6f7f1" }}>
        {children}
      </body>
    </html>
  );
}
