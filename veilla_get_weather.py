import os
import requests
import logging
from dotenv import load_dotenv
from livekit.agents import function_tool

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def get_current_city():
    """
    Automatically detects the user's current city using IP geolocation.
    """
    try:
        response = requests.get("https://ipinfo.io", timeout=5)
        data = response.json()
        city = data.get("city", "Unknown")
        country = data.get("country", "Unknown")
        logger.info(f"📍 Detected location: {city}, {country}")
        return city
    except Exception as e:
        logger.error(f"City detection failed: {e}")
        return "Unknown"

@function_tool
async def get_weather(city: str = "") -> str:
    """
    Provides current weather information for any city worldwide.
    If no city is provided, automatically detects the user's city.

    Example prompts:
    - "What's the weather in London?"
    - "Tokyo का मौसम बताओ"
    - "New York weather"
    - "Paris temperature"
    - "दिल्ली का मौसम"
    - "मुंबई weather"
    """

    # FIXED: Correct environment variable name
    api_key = os.getenv("OPENWEATHER_API_KEY")
    
    # FIXED: Direct fallback if env variable not working
    if not api_key:
        api_key = "d1d7fe3d3655151c794d046c9c2c740a"
        logger.warning("Using direct API key as fallback")
    
    if not api_key:
        logger.error("OpenWeather API key missing!")
        return "Weather service temporarily unavailable. Please try again later."

    # Detect city automatically if not provided
    if not city:
        city = await get_current_city()
        if city == "Unknown":
            return "कृपया अपना city name specify करें, जैसे: 'London का मौसम बताओ' या 'Tokyo weather'"

    logger.info(f"🌤️ Fetching weather for city: {city}")

    # Worldwide city mapping with common names
    city_mapping = {
        # Indian Cities
        "mumbai": "Mumbai", "मुंबई": "Mumbai", "bombay": "Mumbai",
        "delhi": "Delhi", "दिल्ली": "Delhi", "new delhi": "New Delhi",
        "bangalore": "Bengaluru", "बैंगलोर": "Bengaluru", "bengaluru": "Bengaluru",
        "kolkata": "Kolkata", "कोलकाता": "Kolkata", "calcutta": "Kolkata",
        "chennai": "Chennai", "चेन्नई": "Chennai", "madras": "Chennai",
        "pune": "Pune", "पुणे": "Pune",
        "hyderabad": "Hyderabad", "हैदराबाद": "Hyderabad",
        "ahmedabad": "Ahmedabad", "अहमदाबाद": "Ahmedabad",
        "jaipur": "Jaipur", "जयपुर": "Jaipur",
        "lucknow": "Lucknow", "लखनऊ": "Lucknow",
        "baramati": "Baramati", "बारामती": "Baramati",
        
        # International Cities
        "london": "London",
        "new york": "New York",
        "tokyo": "Tokyo",
        "paris": "Paris",
        "dubai": "Dubai",
        "singapore": "Singapore",
        "sydney": "Sydney",
        "toronto": "Toronto",
        "berlin": "Berlin",
        "moscow": "Moscow",
        "beijing": "Beijing",
        "shanghai": "Shanghai",
        "hong kong": "Hong Kong",
        "bangkok": "Bangkok",
        "seoul": "Seoul",
        "rome": "Rome",
        "madrid": "Madrid",
        "amsterdam": "Amsterdam",
        "vienna": "Vienna",
        "prague": "Prague",
        "istanbul": "Istanbul",
        "cairo": "Cairo",
        "mexico city": "Mexico City",
        "sao paulo": "Sao Paulo",
        "buenos aires": "Buenos Aires",
        "cape town": "Cape Town",
        "nairobi": "Nairobi"
    }
    
    # Convert city name to standard format
    city = city_mapping.get(city.lower(), city)

    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": api_key,
        "units": "metric"
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 401:
            logger.error("Invalid API key")
            return "Weather service configuration error. Please contact support."
            
        if response.status_code == 404:
            return f"'{city}' city not found. Please check the city name."
            
        if response.status_code != 200:
            logger.error(f"OpenWeather API error: {response.status_code} - {response.text}")
            return f"Weather information for '{city}' is currently unavailable."

        data = response.json()
        weather = data["weather"][0]["description"].title()
        temperature = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        wind_speed = data["wind"]["speed"]
        feels_like = data["main"]["feels_like"]
        country = data["sys"]["country"] if "sys" in data and "country" in data["sys"] else "Unknown"

        # Bilingual response
        result = (f"📍 Weather in {city}, {country}:\n"
                 f"• Condition: {weather}\n"
                 f"• Temperature: {temperature}°C (Feels like {feels_like}°C)\n"
                 f"• Humidity: {humidity}%\n"
                 f"• Wind Speed: {wind_speed} m/s\n\n"
                 f"🌍 {city}, {country} का मौसम:\n"
                 f"• स्थिति: {weather}\n"
                 f"• तापमान: {temperature}°C ({feels_like}°C जैसा महसूस हो रहा है)\n"
                 f"• नमी: {humidity}%\n"
                 f"• हवा की गति: {wind_speed} m/s")

        logger.info(f"✅ Weather fetched successfully for {city}, {country}")
        return result

    except requests.exceptions.Timeout:
        logger.error("Weather API request timeout")
        return "Weather service is slow to respond. Please try again in a moment."
        
    except requests.exceptions.ConnectionError:
        logger.error("No internet connection")
        return "Internet connection unavailable. Please check your network."
        
    except Exception as e:
        logger.exception(f"Weather fetch failed: {e}")
        return "Weather information currently unavailable. Please try again later."

# Test function for worldwide cities
async def test_worldwide_weather():
    """Test the weather function with worldwide cities"""
    print("🌍 Testing Worldwide Weather...")
    
    test_cities = [
        "Mumbai",
        "Delhi", 
        "London",
        "New York",
        "Tokyo",
        "Paris",
        "Dubai",
        "Sydney"
    ]
    
    for city in test_cities:
        print(f"\n🧪 Testing {city}...")
        result = await get_weather(city)
        print(f"Result: {result}")

if __name__ == "__main__":
    # Run worldwide test
    import asyncio
    asyncio.run(test_worldwide_weather())