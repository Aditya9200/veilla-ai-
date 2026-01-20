# veilla_google_search.py
import os
import requests
import logging
from dotenv import load_dotenv
from livekit.agents import function_tool
from datetime import datetime

# 🔹 Load environment variables from .env file
load_dotenv()

# 🔹 Configure logging for Veilla
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Veilla")

# 🔹 Your API keys (Updated to match .env file)
API_KEY = "AIzaSyANUuvOGW96z26wiQvL2JjGz-IERmdc97g"  # Direct key
SEARCH_ENGINE_ID = "7217cff6f26eb47b6"  # Direct ID

@function_tool
async def google_search(query: str) -> str:
    """
    Veilla Google Search:
    Searches Google and returns the top 3 summarized results — heading and short snippet.
    Keeps results speech-friendly (no raw URLs).
    """

    logger.info(f"🔍 Veilla received search query: {query}")

    # ✅ Check for API keys
    if not API_KEY:
        return "⚠️ GOOGLE_SEARCH_API_KEY missing in environment variables"
    if not SEARCH_ENGINE_ID:
        return "⚠️ SEARCH_ENGINE_ID missing in environment variables"

    # 🔹 Prepare Google Custom Search API request
    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        "key": API_KEY,
        "cx": SEARCH_ENGINE_ID,
        "q": query,
        "num": 3
    }

    try:
        logger.info("🌐 Sending request to Google Custom Search API...")
        response = requests.get(url, params=params, timeout=10)
    except requests.exceptions.RequestException as e:
        logger.error(f"🚫 Request failed: {e}")
        return f"Google Search API request failed: {e}"

    # 🔹 Check response status
    if response.status_code != 200:
        logger.error(f"❌ Google API error: {response.status_code} - {response.text}")
        return f"Google Search API returned an error: {response.status_code} - {response.text}"

    data = response.json()
    results = data.get("items", [])

    if not results:
        logger.info("📭 No results found.")
        return "No results found for your query."

    # 🔹 Format the results for speech/natural display
    formatted = "✨ Here are the top results found by Veilla:\n\n"
    for i, item in enumerate(results, start=1):
        title = item.get("title", "No title")
        snippet = item.get("snippet", "").strip()
        formatted += f"{i}. {title} — {snippet}\n\n"

    return formatted.strip()  # ✅ FIXED: Removed the extra hyphen


@function_tool
async def get_current_datetime() -> str:
    """
    Returns the current date and time in a user-friendly format.
    Used when Veilla is asked about time or date.
    Examples:
    - "अब क्या time हो रहा है?"
    - "आज की तारीख क्या है?"
    - "What's the time right now?"
    """

    now = datetime.now()
    formatted = now.strftime("%d %B %Y, %I:%M %p")  # Example: 17 October 2025, 03:45 PM
    logger.info(f"🕒 Veilla reports current time: {formatted}")
    return formatted


# Test function
async def test_search():
    """Test the search function"""
    print("🧪 Testing Google Search...")
    result = await google_search("latest AI developments")
    print(f"Result: {result}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_search())