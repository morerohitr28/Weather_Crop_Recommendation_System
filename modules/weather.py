
import requests
from datetime import datetime, timedelta


# ==========================================
# API CONFIGURATION
# ==========================================

GEOCODING_URL = (
    "https://geocoding-api.open-meteo.com/v1/search"
)

WEATHER_URL = (
    "https://api.open-meteo.com/v1/forecast"
)

HISTORICAL_URL = (
    "https://archive-api.open-meteo.com/v1/archive"
)

TIMEOUT = 30


# ==========================================
# SEARCH FARM LOCATION
# ==========================================

def search_locations(location):

    location = location.strip()

    if not location:
        raise ValueError("Please enter a location.")

    response = requests.get(
        GEOCODING_URL,
        params={
            "name": location,
            "count": 10,
            "language": "en",
            "format": "json",
            "countryCode": "IN"
        },
        timeout=TIMEOUT
    )

    response.raise_for_status()

    results = response.json().get("results", [])

    if not results:
        raise ValueError(
            "Location not found. Enter a nearby city."
        )

    return results


# ==========================================
# CURRENT WEATHER AND FORECAST
# ==========================================

def fetch_current_weather(latitude, longitude):

    response = requests.get(
        WEATHER_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": (
                "temperature_2m,"
                "relative_humidity_2m,"
                "precipitation,"
                "rain,"
                "weather_code,"
                "wind_speed_10m"
            ),
            "daily": (
                "precipitation_sum,"
                "temperature_2m_max,"
                "temperature_2m_min"
            ),
            "past_days": 7,
            "forecast_days": 8,
            "timezone": "auto"
        },
        timeout=TIMEOUT
    )

    response.raise_for_status()

    return response.json()


# ==========================================
# HISTORICAL RAINFALL
# ==========================================

def fetch_historical_rainfall(
    latitude,
    longitude,
    start_date,
    end_date
):

    response = requests.get(
        HISTORICAL_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "start_date": start_date,
            "end_date": end_date,
            "daily": "precipitation_sum",
            "timezone": "auto"
        },
        timeout=TIMEOUT
    )

    response.raise_for_status()

    daily = response.json()["daily"]

    return dict(zip(
        daily["time"],
        daily["precipitation_sum"]
    ))


# ==========================================
# CALCULATE PRECIPITATION
# ==========================================

def calculate_rainfall(
    rainfall_data,
    start_date,
    end_date
):

    values = []

    date = start_date

    while date <= end_date:

        date_string = date.isoformat()

        value = rainfall_data.get(date_string)

        if value is None:
            raise ValueError(
                f"Missing rainfall data: {date_string}"
            )

        values.append(float(value))

        date += timedelta(days=1)

    return round(sum(values), 2)


# ==========================================
# DEMONSTRATION RAINFALL RISK
# ==========================================

def calculate_rainfall_risk(rainfall):

    if rainfall >= 100:
        return "Very High"

    elif rainfall >= 50:
        return "High"

    elif rainfall >= 20:
        return "Moderate"

    elif rainfall > 0:
        return "Low"

    else:
        return "No Rain Expected"


# ==========================================
# WEATHER CONDITION
# ==========================================

def get_weather_condition(code):

    conditions = {
        0: "Clear Sky",
        1: "Mainly Clear",
        2: "Partly Cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing Rime Fog",
        51: "Light Drizzle",
        53: "Moderate Drizzle",
        55: "Heavy Drizzle",
        56: "Light Freezing Drizzle",
        57: "Heavy Freezing Drizzle",
        61: "Light Rain",
        63: "Moderate Rain",
        65: "Heavy Rain",
        66: "Light Freezing Rain",
        67: "Heavy Freezing Rain",
        71: "Light Snow",
        73: "Moderate Snow",
        75: "Heavy Snow",
        77: "Snow Grains",
        80: "Light Rain Showers",
        81: "Moderate Rain Showers",
        82: "Heavy Rain Showers",
        85: "Light Snow Showers",
        86: "Heavy Snow Showers",
        95: "Thunderstorm",
        96: "Thunderstorm with Hail",
        99: "Thunderstorm with Heavy Hail"
    }

    return conditions.get(code, "Unknown")


# ==========================================
# MAIN AUTOMATIC WEATHER ANALYSIS
# ==========================================

def get_weather_data(latitude, longitude):

    try:

        # Fetch current weather

        weather = fetch_current_weather(
            latitude,
            longitude
        )

        current = weather["current"]

        daily = weather["daily"]

        today = datetime.fromisoformat(
            current["time"]
        ).date()

        yesterday = today - timedelta(days=1)

        # Historical date range
        # Recent 7 days come from Forecast API

        start_date = today - timedelta(days=90)

        historical_end = today - timedelta(days=8)

        rainfall_data = fetch_historical_rainfall(
            latitude,
            longitude,
            start_date.isoformat(),
            historical_end.isoformat()
        )

        # Merge recent and forecast precipitation

        recent_rainfall = dict(zip(
            daily["time"],
            daily["precipitation_sum"]
        ))

        rainfall_data.update(recent_rainfall)

        # Previous 7 days

        rainfall_7_days = calculate_rainfall(
            rainfall_data,
            today - timedelta(days=7),
            yesterday
        )

        # Previous 30 days

        rainfall_30_days = calculate_rainfall(
            rainfall_data,
            today - timedelta(days=30),
            yesterday
        )

        # Previous 90 days

        rainfall_90_days = calculate_rainfall(
            rainfall_data,
            today - timedelta(days=90),
            yesterday
        )

        # Next 7 complete days

        forecast_rainfall = calculate_rainfall(
            rainfall_data,
            today + timedelta(days=1),
            today + timedelta(days=7)
        )

        # Rainfall risk

        rainfall_risk = calculate_rainfall_risk(
            forecast_rainfall
        )

        # Weather information

        temperature = round(
            float(current["temperature_2m"]), 2
        )

        humidity = round(
            float(current["relative_humidity_2m"]), 2
        )

        current_rainfall = round(
            float(current["rain"]), 2
        )

        wind_speed = round(
            float(current["wind_speed_10m"]), 2
        )

        weather_condition = get_weather_condition(
            current["weather_code"]
        )

        # ==================================
        # DEBUG INFORMATION
        # ==================================

        print("\n===== WEATHER ANALYSIS =====")
        print("Latitude:", latitude)
        print("Longitude:", longitude)
        print("Temperature:", temperature)
        print("Humidity:", humidity)
        print("Current Rainfall:", current_rainfall)
        print("Last 7 Days:", rainfall_7_days)
        print("Last 30 Days:", rainfall_30_days)
        print("Last 90 Days:", rainfall_90_days)
        print("Next 7 Days:", forecast_rainfall)
        print("Rainfall Risk:", rainfall_risk)
        print("============================\n")

        # ==================================
        # RETURN WEATHER DATA
        # ==================================

        return {
            "temperature": temperature,
            "humidity": humidity,

            # Retain existing crop model input
            "rainfall": rainfall_30_days,
            "rainfall_period": "Previous 30 days",

            # Additional rainfall information
            "current_rainfall": current_rainfall,
            "rainfall_7_days": rainfall_7_days,
            "rainfall_30_days": rainfall_30_days,
            "rainfall_90_days": rainfall_90_days,
            "forecast_rainfall": forecast_rainfall,

            "rainfall_risk": rainfall_risk,
            "weather_condition": weather_condition,
            "wind_speed": wind_speed,

            "latitude": latitude,
            "longitude": longitude,

            "updated_at": current["time"],
            "source": "Open-Meteo"
        }

    except requests.exceptions.Timeout:

        raise RuntimeError(
            "Weather API request timed out."
        )

    except requests.exceptions.ConnectionError:

        raise RuntimeError(
            "Internet connection unavailable."
        )

    except requests.exceptions.RequestException as e:

        raise RuntimeError(
            f"Weather API error: {e}"
        )

    except Exception as e:

        raise RuntimeError(
            f"Weather analysis failed: {e}"
        )


# ==========================================
# BACKWARD COMPATIBILITY
# ==========================================

def analyze_weather(latitude, longitude):

    return get_weather_data(
        latitude,
        longitude
    )
