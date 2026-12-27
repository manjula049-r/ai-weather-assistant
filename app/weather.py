"""
weather.py - All the code that talks to the Open-Meteo APIs.

Open-Meteo is free and needs no API key.
  1. Geocoding API: turns a city name (e.g. "Boston") into coordinates.
  2. Forecast API: turns coordinates into actual weather data.

IMPORTANT RULE: We never invent weather data. Every number shown to the
user comes straight from Open-Meteo's response.
"""

import httpx

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


async def find_city(name: str) -> list[dict]:
    """Look up a city by name. Returns a list of matches (may be empty).

    If there are several matches, the caller should ask the user
    which city they meant.
    """
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(
            GEOCODING_URL,
            params={"name": name, "count": 5, "language": "en", "format": "json"},
        )
        resp.raise_for_status()
        results = resp.json().get("results", [])

    cities = []
    for r in results:
        cities.append(
            {
                "name": r["name"],
                "country": r.get("country", ""),
                "admin1": r.get("admin1", ""),  # state/region
                "latitude": r["latitude"],
                "longitude": r["longitude"],
            }
        )
    return cities


async def get_forecast(lat: float, lon: float) -> dict:
    """Fetch current weather + a 7-day forecast for a coordinate."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,"
                   "wind_speed_10m,precipitation_probability,weather_code",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,"
                 "precipitation_probability_max",
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
        "forecast_days": 7,
    }
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(FORECAST_URL, params=params)
        resp.raise_for_status()
        return resp.json()


# Open-Meteo uses numeric "weather codes". This map turns them into words.
WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Depositing rime fog",
    51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
    56: "Light freezing drizzle", 57: "Dense freezing drizzle",
    61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
    66: "Light freezing rain", 67: "Heavy freezing rain",
    71: "Slight snowfall", 73: "Moderate snowfall", 75: "Heavy snowfall",
    77: "Snow grains",
    80: "Slight rain showers", 81: "Moderate rain showers", 82: "Violent rain showers",
    85: "Slight snow showers", 86: "Heavy snow showers",
    95: "Thunderstorm", 96: "Thunderstorm with slight hail", 99: "Thunderstorm with heavy hail",
}


def describe_code(code) -> str:
    """Turn a numeric weather code into a human-friendly description."""
    return WEATHER_CODES.get(code, "Unknown")
