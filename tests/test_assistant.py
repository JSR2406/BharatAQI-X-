"""Offline contract tests: synthetic dataset rows, no provider or sensor calls."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
import app as backend


class AssistantTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(backend.app)

    def ask(self, city="Delhi", question="What is the AQI?"):
        return self.client.post("/assistant/chat", json={"city": city, "question": question})

    def test_legacy_services_fail_closed_without_validated_evidence(self):
        with patch.object(backend, "MODEL", object()), patch.object(backend, "HOTSPOT_DATA", object()):
            for path in ("/forecast?city=Delhi", "/hotspots", "/explain"):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 503)
                self.assertEqual(response.json()["detail"]["status"], "unavailable")
            response = self.client.post("/predict", json={"city": "Delhi", "date": "2027-01-02"})
            self.assertEqual(response.status_code, 503)

    def test_analysis_only_summarizes_and_honors_opt_out(self):
        response = self.client.post("/analyze", json={"city": "Delhi", "aqi": 140})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["source"], "User-entered illustrative inputs")
        self.assertTrue(response.json()["is_demo"])
        self.assertIn("not verified", response.json()["analysis"])
        self.assertEqual(self.client.post("/analyze", json={"city": "Delhi", "aqi": 140, "use_mock": False}).status_code, 503)
        self.assertEqual(self.client.post("/analyze", json={"city": "Delhi", "aqi": -3}).status_code, 422)

    def test_startup_never_loads_unreviewed_binary_model(self):
        with patch.object(backend, "MODEL", object()), patch.object(backend, "HOTSPOT_DATA", object()), patch.object(backend, "MASTER_DF", None):
            with patch("pathlib.Path.exists", return_value=False):
                backend._load_resources()
            self.assertIsNone(backend.MODEL)
            self.assertIsNone(backend.HOTSPOT_DATA)

    def test_demo_is_explicit_and_no_fake_time(self):
        with patch.object(backend, "MASTER_DF", None):
            data = self.ask().json()
            self.assertTrue(data["is_demo"])
            self.assertIn("example", data["source"])
            self.assertIsNone(data["updated_at"])
            points = self.client.get("/map-data?pollutant=aqi").json()["data"]
            self.assertTrue(all(p["is_demo"] and p["updated_at"] is None for p in points))

    def test_dataset_uses_latest_valid_timestamp(self):
        dataset = pd.DataFrame({"city": ["Delhi", "Delhi"], "aqi": [77, 140], "date": ["2026-03-01", "2026-03-02"]})
        with patch.object(backend, "MASTER_DF", dataset):
            data = self.ask().json()
            self.assertFalse(data["is_demo"])
            self.assertEqual(data["aqi"], 140)
            self.assertIn("2026-03-02", data["updated_at"])
            self.assertIn("unverified", data["source"])
            missing = self.ask(city="Pune").json()
            self.assertIsNone(missing["aqi"])
            self.assertFalse(missing["is_demo"])

    def test_invalid_latest_and_missing_date_are_not_fabricated(self):
        dataset = pd.DataFrame({"city": ["Delhi", "Delhi"], "aqi": [90, float("nan")], "date": ["2026-01-01", "2026-01-02"]})
        with patch.object(backend, "MASTER_DF", dataset):
            self.assertIsNone(self.ask().json()["aqi"])
        with patch.object(backend, "MASTER_DF", pd.DataFrame({"city": ["Delhi"], "aqi": [100]})):
            data = self.ask().json()
            self.assertEqual(data["aqi"], 100)
            self.assertIsNone(data["updated_at"])

    def test_bad_inputs_and_unsupported_pollutant(self):
        self.assertEqual(self.ask(city="Unknown").status_code, 400)
        self.assertEqual(self.ask(question=" ").status_code, 422)
        self.assertEqual(self.ask(question="x" * 501).status_code, 422)
        self.assertEqual(self.client.get("/map-data?pollutant=unknown").status_code, 400)

    def test_no_aqi_as_other_pollutant(self):
        with patch.object(backend, "MASTER_DF", None):
            self.assertEqual(self.client.get("/map-data?pollutant=pm25").json()["data"], [])

    def test_forecast_and_causality_limitations(self):
        with patch.object(backend, "MASTER_DF", None):
            data = self.ask(question="Forecast tomorrow and cause of fire?").json()
            self.assertIn("cannot establish a reliable forecast", data["answer"])
            self.assertIn("cannot identify", data["answer"])
            self.assertIn("not medical advice", data["disclaimer"])


if __name__ == "__main__":
    unittest.main()
