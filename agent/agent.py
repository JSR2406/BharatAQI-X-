"""Offline educational input summary. No unreviewed LLM call or invented evidence."""
import math


def aqi_category(aqi: float) -> str:
    if aqi <= 50: return "Good"
    if aqi <= 100: return "Satisfactory"
    if aqi <= 200: return "Moderate"
    if aqi <= 300: return "Poor"
    if aqi <= 400: return "Very Poor"
    return "Severe"


def _mock_analysis(data: dict) -> str:
    aqi = float(data["aqi"])
    if not math.isfinite(aqi) or not 0 <= aqi <= 500:
        raise ValueError("Expected a finite AQI value between 0 and 500")
    return (
        f"Illustrative input summary: entered AQI {aqi:g} ({aqi_category(aqi)}). "
        "This is not a verified measurement or model prediction. "
        "No causes, forecasts, health-safety determinations, or regulatory actions "
        "can be established from this input. Consult official local advisories."
    )


class BharatAQIAgent:
    def __init__(self, model_name: str = "qwen3", use_mock: bool = False):
        self.use_mock = use_mock
        if not use_mock:
            raise RuntimeError("Provider analysis is not enabled until source grounding and evaluation are verified.")

    def analyze(self, data: dict) -> str:
        return _mock_analysis(data)


def analyze_location(**kwargs) -> str:
    use_mock = kwargs.pop("use_mock", True)
    return BharatAQIAgent(use_mock=use_mock).analyze(kwargs)
