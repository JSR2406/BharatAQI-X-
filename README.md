# BharatAQI-X: Urban Air Quality Assistant

BharatAQI-X combines an India-focused air-quality dashboard with an urban assistant that helps residents understand city readings, prepare for outdoor activity, and find practical exposure-reduction steps. The assistant is an additional feature; maps, forecasts, explainability, and the original AI analyst remain available.

> **Data transparency:** this repository is a prototype. When an application dataset is configured, city readings are drawn from that dataset. Without one, the assistant explicitly labels its bundled example readings as sample demo data—not live sensor observations. Follow official local advisories for real-time or emergency decisions.

## Features

- India city AQI dashboard and interactive pollution maps.
- Forecast, HCHO hotspot, and model explainability views.
- **Urban air quality assistant:** choose a supported city, ask plain-language questions about AQI, outdoor activity, sensitive groups, pollutants, or forecasts, and receive a readable response with practical next steps.
- Assistant answers use transparent AQI-band rules and a validated city dataset reading when available; the response includes its data source and update timestamp. It does not diagnose illness, infer pollution sources from a single measurement, or claim to forecast from one observation.
- Responsive React + TypeScript frontend and FastAPI backend. Existing AI Analyst remains a separate feature.

## Run locally

### Backend

```bash
cd backend
python -m venv .venv
# Activate the environment, then:
pip install -r requirements-reviewer.txt
uvicorn app:app --reload --port 8000
```

API documentation is available at `http://localhost:8000/docs`. Set `VITE_API_URL` in the frontend environment if the API is hosted somewhere other than `http://localhost:8000`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal. Use **Air Quality Assistant** in the sidebar or visit `/urban-assistant`.

## Assistant endpoint

`POST /assistant/chat`

```json
{
  "city": "Delhi",
  "question": "Is it safe to exercise outdoors today?"
}
```

The response includes nullable AQI/category, answer, general recommendations, data-source label, nullable dataset observation timestamp, demo flag and disclaimer. It refuses to infer health safety, sources or forecasts from a single AQI value. Supported cities are returned by `GET /cities`. Invalid cities and empty/oversized prompts receive validation errors.

## Data and health limitations

- `data/processed/master_dataset.csv` is optional; the backend uses its latest city row when available. It must contain at least `city` and `aqi` columns; pollutant fields such as `pm25`, `pm10`, and `no2` are optional.
- Without the dataset, preconfigured example AQI values are demo-only and are labelled as such in assistant responses. They are not current measurements.
- Air-quality thresholds are informational, and individual health risks vary. The assistant is not medical advice. For symptoms or urgent risk, contact a healthcare professional or follow local public-health guidance.
- The dashboard, maps, forecast and explainability views display visibly labeled bundled examples. The analyst summarizes entered values locally and does not make AI/provider requests or provide causal, forecast or medical claims. The urban assistant alone reads the optional dataset via the API; missing/invalid city rows remain unavailable rather than being filled with sample values. No timestamp is invented for demo data.

## Project structure

```text
agent/                 Existing AI analyst
backend/app.py         FastAPI data and model endpoints
backend/urban_assistant.py  Assistant guidance endpoint logic
frontend/src/pages/    Dashboard pages including UrbanAssistant
frontend/src/lib/api.ts Frontend API client
ml/                    Data and model pipeline
data/                  Optional input and processed datasets
```

## Existing dashboard routes

`/` · `/aqi-map` · `/hcho-map` · `/forecast` · `/explainability` · `/ai-analyst` · `/urban-assistant` · `/about`

## Regression checks

Run `python -m unittest discover -s tests -v` from the repository root after installing backend reviewer requirements, and `npm run test:entry` followed by `npm run build` from `frontend/`. The first checks assistant/map behavior with synthetic data only; the second verifies the React entrypoint and route mount contract. Live backend, sensor data, model validation, provider availability and browser integration are separate release gates.

## Reviewer API boundary

The prediction, forecasting, hotspot and explanation routes deliberately return HTTP 503 until a reviewed model or dataset with documented provenance is provided. The bundled UI charts remain labeled demonstrations; no live sensor or pretrained model is claimed. The analyst summarizes only user-provided illustrative inputs. Provider inference (including direct legacy `agent/agent.py` invocation) is disabled rather than falling back to invented analysis. See [reviewer verification](docs/REVIEWER_IMPLEMENTATION.md).
