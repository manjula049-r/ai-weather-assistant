"""
main.py - The FastAPI server. This is the heart of the application.

It does two things:
  1. Serves the website files (HTML/CSS/JS) from app/static.
  2. Provides an API endpoint /api/ask that the website calls.

Run it with:  uvicorn app.main:app --reload
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import llm, weather

app = FastAPI(title="AI Weather Assistant")

STATIC_DIR = Path(__file__).parent / "static"

# Serve the website files (app.js, styles.css) at their normal URLs.
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class AskRequest(BaseModel):
    """The shape of the data the website sends us."""
    question: str


@app.get("/")
def home():
    """When someone visits the site, show them index.html."""
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/weather")
async def api_weather(lat: float, lon: float):
    """Get weather for specific coordinates (used when the user picks a city)."""
    return await build_weather_response(lat, lon)


@app.post("/api/ask")
async def api_ask(req: AskRequest):
    """The main brain: understand the question, fetch real data, answer."""
    plan = await llm.parse_question(req.question)
    city_name = plan.get("city")

    if not city_name:
        # The AI didn't find a city. Only try the simple word-based guess
        # when the question is actually about weather - otherwise we might
        # geocode random words (e.g. "restaurant" matches a town somewhere!).
        if _mentions_weather(req.question):
            city_name = llm.naive_city_guess(req.question)

    if not city_name:
        # No place (or not a weather question) - show a friendly hint.
        return {"type": "help"}

    cities = await weather.find_city(city_name)

    # If the whole phrase isn't found (e.g. "Toronto Canada"), try the
    # individual words, longest first, until one of them matches a place.
    if not cities and " " in city_name:
        for word in sorted(city_name.split(), key=len, reverse=True):
            cities = await weather.find_city(word)
            if cities:
                break

    if not cities:
        return {"type": "not_found", "city": city_name}

    if len(cities) > 1:
        # Ambiguous city (e.g. "Springfield") - ask the user to pick one.
        return {"type": "ambiguous", "options": cities}

    best = cities[0]
    data = await build_weather_response(best["latitude"], best["longitude"])
    data["city"] = best["name"]
    region = ", ".join(p for p in (best["admin1"], best["country"]) if p)
    data["region"] = "" if region == best["name"] else region
    return data


# If a question contains any of these words, we treat it as weather-related.
WEATHER_WORDS = {
    "weather", "rain", "raining", "rainy", "snow", "snowing", "snowy",
    "sunny", "sun", "cloud", "cloudy", "wind", "windy", "hot", "cold",
    "chilly", "warm", "freezing", "temperature", "humidity", "humid",
    "forecast", "umbrella", "jacket", "coat", "storm", "thunderstorm",
    "drizzle", "hail", "fog", "foggy", "icy", "heat", "degrees", "°c", "°f",
}


def _mentions_weather(question: str) -> bool:
    """Check whether the question is actually about the weather."""
    words = {w.strip("?!.,'\"").lower() for w in question.split()}
    return bool(words & WEATHER_WORDS)


async def build_weather_response(lat: float, lon: float) -> dict:
    """Fetch real weather data and format it nicely for the website."""
    raw = await weather.get_forecast(lat, lon)
    current = raw["current"]
    daily = raw["daily"]

    return {
        "type": "weather",
        "current": {
            "temperature": current["temperature_2m"],
            "feels_like": current["apparent_temperature"],
            "humidity": current["relative_humidity_2m"],
            "wind_speed": current["wind_speed_10m"],
            "rain_probability": current.get("precipitation_probability", 0) or 0,
            "description": weather.describe_code(current["weather_code"]),
        },
        "daily": [
            {
                "date": daily["time"][i],
                "description": weather.describe_code(daily["weather_code"][i]),
                "temp_max": daily["temperature_2m_max"][i],
                "temp_min": daily["temperature_2m_min"][i],
                "rain_probability": daily["precipitation_probability_max"][i] or 0,
            }
            for i in range(len(daily["time"]))
        ],
    }
