import { lazy, Suspense } from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import Layout from "./components/Layout";
import Home from "./pages/Home";
const AQIMap = lazy(() => import("./pages/AQIMap"));
const HCHOMap = lazy(() => import("./pages/HCHOMap"));
const Forecast = lazy(() => import("./pages/Forecast"));
const Explainability = lazy(() => import("./pages/Explainability"));
import AIAnalyst from "./pages/AIAnalyst";
import UrbanAssistant from "./pages/UrbanAssistant";
import About from "./pages/About";
import "leaflet/dist/leaflet.css";
import "./index.css";

export default function App() {
  return (
    <BrowserRouter>
      <Suspense fallback={<main role="status" className="app-main">Loading view…</main>}>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Home />} />
          <Route path="aqi-map" element={<AQIMap />} />
          <Route path="hcho-map" element={<HCHOMap />} />
          <Route path="forecast" element={<Forecast />} />
          <Route path="explainability" element={<Explainability />} />
          <Route path="ai-analyst" element={<AIAnalyst />} />
          <Route path="urban-assistant" element={<UrbanAssistant />} />
          <Route path="about" element={<About />} />
        </Route>
      </Routes>
      </Suspense>
    </BrowserRouter>
  );
}
