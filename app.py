import os
import sqlite3
from datetime import datetime

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request


# Load environment variables from a local .env file when present.
load_dotenv()

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "database.db")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
WEATHER_API_PROVIDER = os.getenv("WEATHER_API_PROVIDER", "weatherapi").lower()


def get_db_connection():
    """Create a SQLite connection with dictionary-style rows."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    """Create the search history table automatically if it does not exist."""
    with get_db_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city_name TEXT,
                temperature REAL,
                weather_condition TEXT,
                search_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.commit()


def insert_search_history(city_name, temperature, weather_condition):
    """Save one successful city search to the database."""
    with get_db_connection() as connection:
        connection.execute(
            """
            INSERT INTO search_history (city_name, temperature, weather_condition)
            VALUES (?, ?, ?)
            """,
            (city_name, temperature, weather_condition),
        )
        connection.commit()


def get_recent_searches(limit=10):
    """Return the most recent searches for display on the home page."""
    with get_db_connection() as connection:
        rows = connection.execute(
            """
            SELECT city_name, temperature, weather_condition, search_time
            FROM search_history
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [dict(row) for row in rows]


def fetch_from_weatherapi(city_name):
    """Fetch current weather data from WeatherAPI.com."""
    response = requests.get(
        "https://api.weatherapi.com/v1/current.json",
        params={"key": WEATHER_API_KEY, "q": city_name, "aqi": "no"},
        timeout=12,
    )
    payload = response.json()

    if response.status_code != 200:
        message = payload.get("error", {}).get("message", "City not found")
        raise ValueError(message)

    location = payload["location"]
    current = payload["current"]

    return {
        "city": location["name"],
        "country": location["country"],
        "temperature_c": current["temp_c"],
        "temperature_f": current["temp_f"],
        "condition": current["condition"]["text"],
        "humidity": current["humidity"],
        "wind_kph": current["wind_kph"],
        "wind_mph": current["wind_mph"],
        "feelslike_c": current["feelslike_c"],
        "feelslike_f": current["feelslike_f"],
        "icon": f"https:{current['condition']['icon']}",
        "date_time": location["localtime"],
    }


def fetch_from_openweathermap(city_name):
    """Fetch current weather data from OpenWeatherMap."""
    response = requests.get(
        "https://api.openweathermap.org/data/2.5/weather",
        params={"appid": WEATHER_API_KEY, "q": city_name, "units": "metric"},
        timeout=12,
    )
    payload = response.json()

    if response.status_code != 200:
        raise ValueError(payload.get("message", "City not found").title())

    weather = payload["weather"][0]
    main = payload["main"]
    wind = payload.get("wind", {})
    timezone_offset = payload.get("timezone", 0)
    local_time = datetime.utcfromtimestamp(payload["dt"] + timezone_offset)

    return {
        "city": payload["name"],
        "country": payload["sys"].get("country", ""),
        "temperature_c": main["temp"],
        "temperature_f": (main["temp"] * 9 / 5) + 32,
        "condition": weather["description"].title(),
        "humidity": main["humidity"],
        "wind_kph": wind.get("speed", 0) * 3.6,
        "wind_mph": wind.get("speed", 0) * 2.23694,
        "feelslike_c": main["feels_like"],
        "feelslike_f": (main["feels_like"] * 9 / 5) + 32,
        "icon": f"https://openweathermap.org/img/wn/{weather['icon']}@2x.png",
        "date_time": local_time.strftime("%Y-%m-%d %H:%M"),
    }


def fetch_weather(city_name):
    """Choose the configured provider and fetch weather data."""
    if not WEATHER_API_KEY:
        raise RuntimeError("Missing WEATHER_API_KEY environment variable.")

    if WEATHER_API_PROVIDER == "openweathermap":
        return fetch_from_openweathermap(city_name)

    return fetch_from_weatherapi(city_name)


@app.route("/", methods=["GET"])
def home():
    """Render the home page with recent search history."""
    return render_template("index.html")


@app.route("/history", methods=["GET"])
def history():
    """Return recent search history as JSON for the frontend."""
    return jsonify({"recent_searches": get_recent_searches()})


@app.route("/weather", methods=["POST"])
def weather():
    """Receive a city name, fetch weather data, store history, and return JSON."""
    data = request.get_json(silent=True) or request.form
    city_name = (data.get("city") or "").strip()

    if not city_name:
        return jsonify({"success": False, "message": "Please enter a city name."}), 400

    try:
        weather_data = fetch_weather(city_name)
        insert_search_history(
            weather_data["city"],
            weather_data["temperature_c"],
            weather_data["condition"],
        )

        return jsonify(
            {
                "success": True,
                "weather": weather_data,
                "recent_searches": get_recent_searches(),
            }
        )
    except ValueError as error:
        return jsonify({"success": False, "message": str(error) or "City not found."}), 404
    except requests.RequestException:
        return (
            jsonify(
                {
                    "success": False,
                    "message": "Weather service is unavailable. Please try again later.",
                }
            ),
            503,
        )
    except RuntimeError as error:
        return jsonify({"success": False, "message": str(error)}), 500
    except sqlite3.Error:
        return (
            jsonify(
                {
                    "success": False,
                    "message": "Database error. Please redeploy or restart the app.",
                }
            ),
            500,
        )


# Initialize SQLite when Gunicorn imports app:app on Render.
init_db()


if __name__ == "__main__":
    app.run(debug=True)
