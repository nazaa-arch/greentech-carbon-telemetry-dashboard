# Green-Tech & Carbon Telemetry Dashboard

[![CI](https://github.com/nazaa-arch/greentech-carbon-telemetry-dashboard/actions/workflows/ci.yml/badge.svg)](https://github.com/nazaa-arch/greentech-carbon-telemetry-dashboard/actions/workflows/ci.yml) ![Update](https://img.shields.io/badge/label-update%20%7C%202026--12--19-2ea44f) ![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

Dashboard dan mesin analitik efisiensi energi & telemetri karbon **Scope 1, 2, dan 3** berbasis **TypeScript/Next.js + Python** dengan deteksi anomali lonjakan energi (**z-score**) serta pelacakan target reduksi emisi.

## Fitur Utama / Key Features
- **Scope 1-3 Emission Factor Calculator (`carbon_telemetry/calculator.py`)**: Mengonversi konsumsi BBM (diesel/bensin/gas), listrik grid (kWh), logistik (ton-km), dan cloud compute ke `kgCO2e`.
- **Z-Score Energy Spike Anomaly Detector (`carbon_telemetry/analytics.py`)**: Mendeteksi lonjakan pemakaian listrik secara otomatis berdasarkan ambang batas z-score.
- **Reduction Target Tracker & Forecast**: Menghitung pencapaian reduksi emisi dibanding baseline, gap menuju target, dan proyeksi periode berikutnya.
- **Next.js 15 Carbon Telemetry Dashboard & API (`src/app/`)**: UI untuk memantau breakdown Scope 1-3, mencatat telemetri baru, dan melihat alert anomali via `/api/telemetry`.

## Penggunaan / Usage

### Python CLI (Zero Dependencies)
```bash
python -m carbon_telemetry.cli \
  --input sample_data/telemetry.json \
  --baseline-kg 1200 \
  --target-reduction-pct 20 \
  --z-threshold 2.0
```

### Next.js Dashboard
```bash
npm install
npm run dev
```

## Menjalankan Pengujian / Running Tests
```bash
python -m unittest discover -s tests -v
```

## License
MIT License - Copyright (c) 2026 Muhammad Naza Firmansyah
