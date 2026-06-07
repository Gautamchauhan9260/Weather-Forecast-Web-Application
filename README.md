# Weather Forecast Web Application

A beginner-friendly full-stack weather app built with Flask, HTML, CSS, JavaScript, SQLite, and a real-time weather API.

## Features

- Search current weather by city name
- Shows city, country, temperature, condition, humidity, wind speed, feels-like temperature, weather icon, and local date/time
- Stores successful searches in SQLite
- Displays the last 10 searches
- Dark and light mode
- Celsius and Fahrenheit switch
- Loading spinner, empty input validation, and graceful API error messages
- Responsive glassmorphism interface

## Project Structure

```text
weather-app/
├── app.py
├── database.db
├── templates/
│   └── index.html
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── script.js
│   └── images/
├── requirements.txt
└── README.md
```

`database.db` is created automatically the first time the app starts.

## Setup

1. Create and activate a virtual environment.

```bash
python -m venv venv
venv\Scripts\activate
```

On macOS or Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies.

```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the `weather-app` folder.

For WeatherAPI.com:

```env
WEATHER_API_KEY=your_weatherapi_key_here
WEATHER_API_PROVIDER=weatherapi
```

For OpenWeatherMap:

```env
WEATHER_API_KEY=your_openweathermap_key_here
WEATHER_API_PROVIDER=openweathermap
```

If `WEATHER_API_PROVIDER` is omitted, the app uses WeatherAPI.com by default.

4. Run the application.

```bash
python app.py
```

5. Open the app in your browser.

```text
http://127.0.0.1:5000
```

## How To Get A Free API Key

### WeatherAPI.com

1. Visit `https://www.weatherapi.com/`.
2. Create a free account.
3. Copy your API key from the account dashboard.
4. Add it to `.env` as `WEATHER_API_KEY`.
5. Set `WEATHER_API_PROVIDER=weatherapi`.

### OpenWeatherMap

1. Visit `https://openweathermap.org/api`.
2. Create a free account.
3. Subscribe to the Current Weather Data API.
4. Copy your API key from your account page.
5. Add it to `.env` as `WEATHER_API_KEY`.
6. Set `WEATHER_API_PROVIDER=openweathermap`.

OpenWeatherMap keys can take a little time to activate after signup.

## Database

The app creates this SQLite table automatically:

```sql
CREATE TABLE search_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    city_name TEXT,
    temperature REAL,
    weather_condition TEXT,
    search_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

Successful searches are saved after the API returns valid weather data. Invalid cities and failed API calls are not saved.

## Notes

- Never commit your `.env` file or API key to a public repository.
- The backend returns JSON from `/weather`, so the page updates dynamically without a full reload.
- The frontend stores theme and temperature unit preferences in browser `localStorage`.
