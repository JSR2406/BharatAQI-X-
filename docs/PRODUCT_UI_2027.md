# BharatAQI-X — air intelligence lab

The Jan 2 interface uses the approved VentureOS V2 quality benchmark, **not its visual template**. It retains the existing React/FastAPI/Leaflet application and all routes.

## Design
- Original air-contour emblem and locally served favicon; warm moss/petrol research palette and editorial typography; a static atmospheric illustration explicitly marked decorative, with no measured wind or forecast encoded.
- Evidence-before-action overview: source/timestamp limitations next to a map CTA, calculated example-only totals, a searchable and sortable accessible city table, labeled AQI category bands, and immediate links into existing pollutant and assistant workflows.
- Responsive labeled navigation (not an unexplained icon-only rail), keyboard focus and skip link; no external font requests; no new motion dependency; reduced-motion styles.
- The public product inspiration was [IQAir's city map](https://www.iqair.com/in-en/air-quality-map/india/maharashtra/pune) for geographic exploration with source context and [AirNow's AQI Basics](https://www.airnow.gov/aqi/aqi-basics/) for numeric-plus-label categories. AirNow uses a different U.S. index; this UI retains its existing India-style bands. No reference assets or code were imported.

## Boundaries
Home and map show bundled examples only. No live sensor claim, invented timestamp, national statistic or clinical recommendation is introduced. Historical models remain gated by the previous review branch. Existing API and storage are not changed. The Air Quality Assistant consumes its existing response schema; errors remain visible. Map tiles retain their existing external provider. The historical Plotly bundle remains lazy-loaded.

## Verification
```sh
cd frontend
npm ci --ignore-scripts --no-audit --no-fund
npm run test:entry
npm run build
npm run lint
# backend, separately:
cd ../backend
python -m uvicorn app:app --host 127.0.0.1 --port 8000
# frontend: VITE_API_URL=http://127.0.0.1:8000 npm run dev
```
Browser acceptance checks exercise keyboard-visible navigation, a clean desktop and 390 px reduced-motion context, search / sort / no matches and the local source-aware assistant with actual API. The hosted deployment, live station ingestion, real environmental validation and current public health monitoring are not established by this UI review.
