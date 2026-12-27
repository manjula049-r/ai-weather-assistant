// app.js - Makes the website interactive.
// It sends the user's question to the FastAPI server and displays the answer.

let unit = "celsius"; // or "fahrenheit"
let lastLocation = null; // { lat, lon, name } of the last shown city

// ---------- Element shortcuts ----------
const $ = (id) => document.getElementById(id);
const form = $("ask-form");
const questionInput = $("question");
const result = $("result");
const message = $("message");
const cityPicker = $("city-picker");

// ---------- Unit toggle ----------
$("btn-celsius").addEventListener("click", () => setUnit("celsius"));
$("btn-fahrenheit").addEventListener("click", () => setUnit("fahrenheit"));

function setUnit(newUnit) {
  unit = newUnit;
  $("btn-celsius").classList.toggle("active", unit === "celsius");
  $("btn-fahrenheit").classList.toggle("active", unit === "fahrenheit");
  if (lastLocation) loadWeather(lastLocation.lat, lastLocation.lon, lastLocation.label);
}

function convertTemp(celsius) {
  return unit === "celsius" ? celsius : celsius * 9 / 5 + 32;
}
function tempStr(celsius) {
  return `${Math.round(convertTemp(celsius))}°`;
}

// ---------- Form submit ----------
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const q = questionInput.value.trim();
  if (!q) return;
  hideAll();
  message.textContent = "Thinking…";
  message.classList.remove("hidden");

  try {
    const resp = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: q }),
    });
    const data = await resp.json();
    handleResponse(data);
  } catch (err) {
    showError("Something went wrong talking to the server. Is it running?");
  }
});

function handleResponse(data) {
  hideAll();
  if (data.type === "weather") {
    showWeather(data.city, data.region, data);
  } else if (data.type === "ambiguous") {
    showCityPicker(data.options);
  } else if (data.type === "not_found") {
    showError(`I couldn't find a city called "${data.city}". Try checking the spelling.`);
  } else {
    message.textContent = 'Ask me about the weather in any city, e.g. "What\'s the weather in London?"';
    message.classList.remove("hidden");
  }
}

// ---------- Ambiguous city: let user pick ----------
function showCityPicker(options) {
  const box = $("city-options");
  box.innerHTML = "";
  options.forEach((city) => {
    const btn = document.createElement("button");
    const region = [city.admin1, city.country].filter(Boolean).join(", ");
    btn.textContent = `${city.name}${region ? " — " + region : ""}`;
    btn.addEventListener("click", () => {
      cityPicker.classList.add("hidden");
      loadWeather(city.latitude, city.longitude, city.name, region);
    });
    box.appendChild(btn);
  });
  cityPicker.classList.remove("hidden");
}

// ---------- Load weather for coordinates ----------
async function loadWeather(lat, lon, name, region = "") {
  hideAll();
  message.textContent = "Loading weather…";
  message.classList.remove("hidden");
  try {
    const resp = await fetch(`/api/weather?lat=${lat}&lon=${lon}`);
    const data = await resp.json();
    hideAll();
    lastLocation = { lat, lon, label: name };
    showWeather(name, region, data);
  } catch {
    hideAll();
    showError("Could not load the weather. Please try again.");
  }
}

// ---------- Display weather ----------
function showWeather(name, region, data) {
  const title = region ? `${name}, ${region}` : name;
  const today = new Date().toLocaleDateString(undefined, {
    weekday: "long", year: "numeric", month: "long", day: "numeric",
  });
  $("location-title").textContent = `${title} — ${today}`;

  const c = data.current;
  $("current-description").textContent = c.description;
  $("m-temp").textContent = tempStr(c.temperature);
  $("m-feels").textContent = tempStr(c.feels_like);
  $("m-humidity").textContent = `${c.humidity}%`;
  const wind = unit === "celsius" ? `${c.wind_speed} km/h` : `${(c.wind_speed * 0.621371).toFixed(1)} mph`;
  $("m-wind").textContent = wind;
  $("m-rain").textContent = `${c.rain_probability}%`;

  const forecastBox = $("forecast");
  forecastBox.innerHTML = "";
  data.daily.forEach((day) => {
    const d = new Date(day.date + "T12:00:00");
    const div = document.createElement("div");
    div.className = "day";
    div.innerHTML = `
      <span class="date">${d.toLocaleDateString(undefined, { weekday: "short", month: "short", day: "numeric" })}</span>
      <span class="desc">${day.description}</span>
      <span class="temps">${tempStr(day.temp_max)} / ${tempStr(day.temp_min)}</span>
      <span class="rain">☔ ${day.rain_probability}%</span>
    `;
    forecastBox.appendChild(div);
  });

  result.classList.remove("hidden");
}

function showError(text) {
  message.textContent = text;
  message.classList.remove("hidden");
}

function hideAll() {
  result.classList.add("hidden");
  message.classList.add("hidden");
  cityPicker.classList.add("hidden");
}
