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

## How to put it online (Railway — free plan)

This gives you a public link like `https://your-app.up.railway.app` that anyone can open.

### 1. Create the two accounts (both free)
- [GitHub](https://github.com) — stores the code online
- [Railway](https://railway.app) — hosts the app (sign in **with GitHub**)

### 2. Put the code on GitHub
- Create a new **empty** repository on GitHub (do NOT let it add a README — we have one).
- In a terminal opened inside this project folder, run:
  ```
  git init
  git add .
  git commit -m "Weather assistant"
  git branch -M main
  git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPO-NAME.git
  git push -u origin main
  ```
- The `.gitignore` file makes sure your secret `.env` file is **never** uploaded.

### 3. Deploy on Railway
1. On Railway, click **New Project → Deploy from GitHub repo** and pick your repo.
2. Once it builds, open your service → **Variables** tab and add:
   - `LLM_API_KEY` = your OpenRouter key (same one from `.env`)
   - `LLM_BASE_URL` = `https://openrouter.ai/api/v1`
   - `LLM_MODEL` = `meta-llama/llama-3.3-70b-instruct:free`
3. Go to **Settings → Networking → Generate Domain** to get your public HTTPS link.

> The `Procfile` file tells Railway how to start the app. Railway sets the port
> automatically, so no other configuration is needed.

## Status

- [x] Project structure
- [x] Backend & frontend code
- [x] Prepared for Railway deployment (Procfile + .gitignore)
- [ ] Upload code to GitHub
- [ ] Deploy on Railway & get public link
