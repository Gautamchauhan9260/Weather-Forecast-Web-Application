const form = document.getElementById("weatherForm");
const cityInput = document.getElementById("cityInput");
const message = document.getElementById("message");
const spinner = document.getElementById("loadingSpinner");
const weatherCard = document.getElementById("weatherCard");
const historyList = document.getElementById("historyList");
const themeToggle = document.getElementById("themeToggle");
const themeIcon = document.getElementById("themeIcon");
const unitButtons = document.querySelectorAll(".unit-button");

let currentWeather = null;
let selectedUnit = localStorage.getItem("weather-unit") || "c";

// Restore saved theme and unit preferences when the page loads.
if (localStorage.getItem("weather-theme") === "dark") {
    document.body.classList.add("dark");
    themeIcon.textContent = "Light";
} else {
    themeIcon.textContent = "Dark";
}

setActiveUnit(selectedUnit);
loadInitialHistory();

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const city = cityInput.value.trim();
    clearMessage();

    if (!city) {
        showMessage("Please enter a city name.");
        cityInput.focus();
        return;
    }

    setLoading(true);

    try {
        const response = await fetch("/weather", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ city }),
        });

        const data = await parseJsonResponse(response);

        if (!response.ok || !data.success) {
            throw new Error(data.message || "City not found.");
        }

        currentWeather = data.weather;
        renderWeather();
        renderHistory(data.recent_searches);
        cityInput.value = "";
    } catch (error) {
        weatherCard.classList.add("hidden");
        showMessage(error.message || "Unable to fetch weather right now.");
    } finally {
        setLoading(false);
    }
});

themeToggle.addEventListener("click", () => {
    document.body.classList.toggle("dark");
    const isDark = document.body.classList.contains("dark");
    localStorage.setItem("weather-theme", isDark ? "dark" : "light");
    themeIcon.textContent = isDark ? "Light" : "Dark";
});

unitButtons.forEach((button) => {
    button.addEventListener("click", () => {
        selectedUnit = button.dataset.unit;
        localStorage.setItem("weather-unit", selectedUnit);
        setActiveUnit(selectedUnit);
        renderWeather();
    });
});

function renderWeather() {
    if (!currentWeather) {
        return;
    }

    const isCelsius = selectedUnit === "c";
    const temperature = isCelsius ? currentWeather.temperature_c : currentWeather.temperature_f;
    const feelsLike = isCelsius ? currentWeather.feelslike_c : currentWeather.feelslike_f;
    const wind = isCelsius ? currentWeather.wind_kph : currentWeather.wind_mph;
    const windUnit = isCelsius ? "kph" : "mph";
    const unitLabel = isCelsius ? "°C" : "°F";

    document.getElementById("dateTime").textContent = currentWeather.date_time;
    document.getElementById("locationName").textContent = `${currentWeather.city}, ${currentWeather.country}`;
    document.getElementById("condition").textContent = currentWeather.condition;
    document.getElementById("temperature").textContent = Math.round(temperature);
    document.getElementById("unitLabel").textContent = unitLabel;
    document.getElementById("feelsLike").textContent = `${Math.round(feelsLike)}${unitLabel}`;
    document.getElementById("humidity").textContent = `${currentWeather.humidity}%`;
    document.getElementById("windSpeed").textContent = `${Number(wind).toFixed(1)} ${windUnit}`;

    const icon = document.getElementById("weatherIcon");
    icon.src = currentWeather.icon;
    icon.alt = `${currentWeather.condition} weather icon`;

    weatherCard.classList.remove("hidden");
}

function renderHistory(searches) {
    if (!searches || searches.length === 0) {
        historyList.innerHTML = '<p class="empty-history">No searches yet.</p>';
        return;
    }

    historyList.innerHTML = searches
        .map((search) => {
            return `
                <article class="history-item">
                    <div>
                        <strong>${escapeHtml(search.city_name)}</strong>
                        <span>${escapeHtml(search.weather_condition)}</span>
                    </div>
                    <div class="history-meta">
                        <strong>${Number(search.temperature).toFixed(1)}°C</strong>
                        <span>${escapeHtml(search.search_time)}</span>
                    </div>
                </article>
            `;
        })
        .join("");
}

function setActiveUnit(unit) {
    unitButtons.forEach((button) => {
        button.classList.toggle("active", button.dataset.unit === unit);
    });
}

function setLoading(isLoading) {
    spinner.classList.toggle("hidden", !isLoading);
    form.querySelector("button[type='submit']").disabled = isLoading;
}

function showMessage(text) {
    message.textContent = text;
}

function clearMessage() {
    message.textContent = "";
}

function escapeHtml(value) {
    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}

async function loadInitialHistory() {
    if (window.location.protocol === "file:") {
        return;
    }

    try {
        const response = await fetch("/history");
        const data = await parseJsonResponse(response);
        renderHistory(data.recent_searches);
    } catch (error) {
        renderHistory([]);
    }
}

async function parseJsonResponse(response) {
    const contentType = response.headers.get("content-type") || "";

    if (!contentType.includes("application/json")) {
        throw new Error("Server returned an error page. Check Render environment variables and redeploy.");
    }

    return response.json();
}
