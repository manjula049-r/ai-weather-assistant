# AI Weather Assistant

Ask weather questions in plain English — no AI subscription needed.
Built with **Python + FastAPI** on the backend and plain **HTML/CSS/JavaScript** on the frontend.

- **Location lookup:** [Open-Meteo Geocoding API](https://open-meteo.com/en/docs/geocoding-api) (free, no key)
- **Weather data:** [Open-Meteo Weather API](https://open-meteo.com/en/docs) (free, no key)
- **Question understanding:** any OpenAI-compatible LLM API (needs an API key)

> The app **never invents weather data** — every number comes straight from Open-Meteo.

## Features

- Ask questions like *"Will it rain tomorrow in Boston?"*
- Today's weather + 7-day forecast
- Temperature, feels-like, humidity, wind speed, rain probability
- Celsius / Fahrenheit toggle
- Asks you to choose a city when the name is ambiguous
- Simple, modern, mobile-friendly design

## Project structure

```
├── requirements.txt      Python packages needed
├── app/
│   ├── main.py           FastAPI server (web pages + API endpoints)
│   ├── weather.py        Open-Meteo API calls (geocoding + forecast)
│   ├── llm.py            LLM call that understands your question
│   └── static/
│       ├── index.html    The web page
│       ├── styles.css    The styling
│       └── app.js        The interactivity
```

## How to run it (step by step)

### 1. Install Python 3.10+
Download from [python.org](https://www.python.org/downloads/) if you don't have it.

### 2. Open a terminal in this project folder
In File Explorer, open the project folder, type `cmd` in the address bar and press Enter.

### 3. Install the packages
```
pip install -r requirements.txt
```

### 4. (Optional but recommended) Add your LLM API key

Easiest way: **double-click `start.bat`** after pasting your OpenRouter API key
into it (see the instructions inside that file). It sets everything up and
starts the app.

Prefer manual setup? Set these environment variables before starting the server:

```
set LLM_API_KEY=your-key-here
set LLM_BASE_URL=https://openrouter.ai/api/v1
set LLM_MODEL=meta-llama/llama-3.3-70b-instruct:free
```

Any OpenAI-compatible provider works — just change `LLM_BASE_URL` and `LLM_MODEL`.

### 5. Start the app
```
uvicorn app.main:app --reload
```

### 6. Open the website
Go to [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.

## How to put it online (Render — free plan)

This gives you a public link like `https://your-app.onrender.com` that anyone can open.

1. Sign in at [Render](https://render.com) **with GitHub**.
2. **New + → Web Service** → connect the `ai-weather-assistant` repository.
3. Keep the autofilled settings, pick the **Free** plan, and add these environment variables:
   - `LLM_API_KEY` = your OpenRouter key (same one from `.env`)
   - `LLM_BASE_URL` = `https://openrouter.ai/api/v1`
   - `LLM_MODEL` = your chosen model (e.g. `nvidia/nemotron-3.5-lightning:free`)
4. Click **Deploy Web Service**. Render builds and hosts it; your link appears on the service page.

> The `Procfile` file tells Render how to start the app, and Render sets the
> port automatically, so no other configuration is needed.

## Status

- [x] Project structure
- [x] Backend & frontend code
- [x] Prepared for deployment (Procfile + .gitignore)
- [x] Code on GitHub: https://github.com/manjula049-r/ai-weather-assistant
- [x] **Deployed & live:** https://ai-weather-assistant-s1qp.onrender.com
  (hosted free on Render; the free instance sleeps when idle, so the very
  first visit after a break may take up to ~1 minute to load)
