"""Weather tool with OpenWeatherMap and Open-Meteo fallback"""
import os
import requests
from geopy.geocoders import Nominatim
from langchain_core.tools import tool
from dotenv import load_dotenv

load_dotenv()

@tool
def get_weather(city: str) -> str:
    """
    Get current weather information for a city.
    Uses OpenWeatherMap as primary and Open-Meteo as fallback.
    
    Args:
        city: Name of the city to get weather for
        
    Returns:
        Weather information as a formatted string
    """
    owm_key = os.getenv("OPENWEATHER_API_KEY")
    
    # Try OpenWeatherMap first if key exists
    if owm_key:
        try:
            owm_url = f"https://api.openweathermap.org/data/2.5/weather"
            params = {
                "q": city,
                "appid": owm_key,
                "units": "metric"
            }
            response = requests.get(owm_url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                temp = data["main"]["temp"]
                humidity = data["main"]["humidity"]
                wind = data["wind"]["speed"]
                condition = data["weather"][0]["description"].capitalize()
                location_name = f"{data['name']}, {data['sys']['country']}"
                
                return f"""Weather in {location_name} (via OpenWeatherMap):
- Temperature: {temp}°C
- Condition: {condition}
- Humidity: {humidity}%
- Wind Speed: {wind} m/s"""
            else:
                # OWM failed (likely key issue), fallback happens below
                pass
        except Exception:
            # Silently fallback on failure
            pass

    # Fallback to Open-Meteo
    try:
        # Step 1: Geocode the city name to get coordinates
        geolocator = Nominatim(user_agent="weather_agent")
        location = geolocator.geocode(city)
        
        if not location:
            return f"Sorry, I couldn't find the city '{city}'. Please check the spelling and try again."
        
        lat, lon = location.latitude, location.longitude
        
        # Step 2: Get weather data from Open-Meteo API
        weather_url = f"https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
            "temperature_unit": "celsius",
            "wind_speed_unit": "kmh"
        }
        
        response = requests.get(weather_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        current = data.get("current", {})
        temp = current.get("temperature_2m")
        humidity = current.get("relative_humidity_2m")
        wind_speed = current.get("wind_speed_10m")
        weather_code = current.get("weather_code")
        
        weather_descriptions = {
            0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
            45: "Foggy", 48: "Depositing rime fog", 51: "Light drizzle", 53: "Moderate drizzle",
            55: "Dense drizzle", 61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
            71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow", 77: "Snow grains",
            80: "Slight rain showers", 81: "Moderate rain showers", 82: "Violent rain showers",
            85: "Slight snow showers", 86: "Heavy snow showers", 95: "Thunderstorm",
            96: "Thunderstorm with slight hail", 99: "Thunderstorm with heavy hail"
        }
        
        condition = weather_descriptions.get(weather_code, "Unknown")
        
        return f"""Weather in {location.address} (via Open-Meteo):
- Temperature: {temp}°C
- Condition: {condition}
- Humidity: {humidity}%
- Wind Speed: {wind_speed} km/h"""
        
    except requests.exceptions.RequestException as e:
        return f"Error fetching weather data: {str(e)}"
    except Exception as e:
        return f"An error occurred: {str(e)}"
