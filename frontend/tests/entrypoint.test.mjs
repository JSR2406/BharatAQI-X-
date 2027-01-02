import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
const read = path => readFile(new URL(path, import.meta.url), 'utf8');

test('index provides a root and main mounts the actual application', async () => {
  const html = await read('../index.html');
  const entry = await read('../src/main.tsx');
  assert.match(html, /id="root"/);
  assert.match(html, /src="\/src\/main\.tsx"/);
  assert.match(entry, /from "react-dom\/client"/);
  assert.match(entry, /import App from "\.\/App"/);
  assert.match(entry, /getElementById\("root"\)/);
  assert.match(entry, /createRoot\(root\)\.render\(<StrictMode><App \/>/);
});

test('app registers the original dashboard and assistant routes', async () => {
  const app = await read('../src/App.tsx');
  for (const route of ['aqi-map', 'hcho-map', 'forecast', 'explainability', 'ai-analyst', 'urban-assistant', 'about']) {
    assert.ok(app.includes('path="' + route + '"'), route);
  }
  assert.match(app, /<Route index element=\{<Home \/>\}/);
});

test('example dashboard, forecast, and analyst are clearly labeled', async () => {
  const home = await read('../src/pages/Home.tsx');
  const map = await read('../src/pages/AQIMap.tsx');
  const forecast = await read('../src/pages/Forecast.tsx');
  const analyst = await read('../src/pages/AIAnalyst.tsx');
  assert.match(home, /bundled examples, not live measurements/);
  assert.match(map, /not current OpenAQ/);
  assert.match(forecast, /Not a trained-model forecast/);
  assert.doesNotMatch(forecast, /Math\.random/);
  assert.match(analyst, /no LLM or live sensor call/);
  assert.doesNotMatch(analyst, /vehicular ~45%|Use rescue inhaler|GRAP Stage/);
});

test('assistant never merges sample AQI into missing dataset rows', async () => {
  const src = await read('../src/pages/UrbanAssistant.tsx');
  assert.match(src, /typeof value === "number" && Number\.isFinite\(value\)/);
  assert.doesNotMatch(src, /INDIA_CITIES_MOCK\.find/);
  assert.match(src, /No observation timestamp/);
});

test('review atlas provides source-first navigation and real city controls', async () => {
  const home = await read('../src/pages/Home.tsx');
  const layout = await read('../src/components/Layout.tsx');
  const css = await read('../src/assistant.css');
  assert.match(home, /INDIA_CITIES_MOCK\s*\.filter/);
  assert.match(home, /No matching example city/);
  assert.match(home, /decorative, not a measurement/);
  assert.match(home, /No verified observation time/);
  assert.match(layout, /Skip to content/);
  assert.match(layout, /aria-label="Main navigation"/);
  assert.match(css, /prefers-reduced-motion:reduce/);
});
