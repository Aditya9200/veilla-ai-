import logging
import os
from livekit.agents import function_tool
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ✅ Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Veilla_Reasoning")

# Import the weather function
try:
    from veilla_get_weather import get_weather
    WEATHER_AVAILABLE = True
    logger.info("✅ Weather tool successfully imported")
except ImportError as e:
    WEATHER_AVAILABLE = False
    logger.warning(f"❌ Weather tool not available: {e}")

@function_tool
async def thinking_capability(question: str) -> str:
    """
    Veilla का logical reasoning tool.
    ये tool user के सवालों का detailed analysis करता है
    और reasoning, calculation, या explanation provide करता है।

    Example:
    - "Explain how AI learns from data"
    - "Why does the sun rise in the east?"
    - "What's the weather in Mumbai?"
    """

    try:
        logger.info(f"🧠 Veilla is thinking about: {question}")

        # If question is about weather and weather tool is available
        if any(word in question.lower() for word in ['weather', 'मौसम', 'तापमान', 'बारिश', 'humidity', 'temperature']) and WEATHER_AVAILABLE:
            logger.info("🌤️ Redirecting to weather tool...")
            
            # Extract city name from question
            city = ""
            # In the city_keywords dictionary, add these international cities:
            city_keywords = {
                            # Indian Cities
                            'mumbai': 'mumbai', 'मुंबई': 'mumbai', 'bombay': 'mumbai',
                            'delhi': 'delhi', 'दिल्ली': 'delhi', 'new delhi': 'delhi',
                            'bangalore': 'bangalore', 'बैंगलोर': 'bangalore', 'bengaluru': 'bangalore',
                            'kolkata': 'kolkata', 'कोलकाता': 'kolkata', 'calcutta': 'kolkata',
                            'chennai': 'chennai', 'चेन्नई': 'chennai', 'madras': 'chennai',
                            'pune': 'pune', 'पुणे': 'pune',
                            'hyderabad': 'hyderabad', 'हैदराबाद': 'hyderabad',
                            'ahmedabad': 'ahmedabad', 'अहमदाबाद': 'ahmedabad',
                            'jaipur': 'jaipur', 'जयपुर': 'jaipur',
                            'lucknow': 'lucknow', 'लखनऊ': 'lucknow',
                            'baramati': 'baramati', 'बारामती': 'baramati', 'baramti': 'baramati',
                            
                            # International Cities
                            'london': 'london',
                            'new york': 'new york', 'ny': 'new york', 'nyc': 'new york',
                            'tokyo': 'tokyo',
                            'paris': 'paris',
                            'dubai': 'dubai',
                            'singapore': 'singapore',
                            'sydney': 'sydney',
                            'toronto': 'toronto',
                            'berlin': 'berlin',
                            'moscow': 'moscow',
                            'beijing': 'beijing',
                            'shanghai': 'shanghai',
                            'hong kong': 'hong kong',
                            'bangkok': 'bangkok',
                            'seoul': 'seoul',
                            'rome': 'rome',
                            'madrid': 'madrid'
                        }
                            

            
            for keyword, city_name in city_keywords.items():
                if keyword in question.lower():
                    city = city_name
                    break
            
            # FIXED: Use await directly instead of asyncio.run()
            weather_result = await get_weather(city)
            return weather_result

        # Basic logical reasoning simulation
        elif "ai" in question.lower() or "artificial intelligence" in question.lower():
            return ("🤖 AI data से patterns सीखता है। "
                    "Machine Learning algorithms data analyze करते हैं "
                    "और predictions या decisions लेते हैं बिना explicitly programming के।\n\n"
                    "**Process:** Data → Training → Model → Predictions")
        
        elif "weather" in question.lower() and not WEATHER_AVAILABLE:
            return ("🌤️ Weather information के लिए, कृपया specific city का नाम बताएं। "
                    "जैसे: 'मुंबई का मौसम बताओ' या 'What's the weather in Delhi?'")
        
        elif "sun" in question.lower() or "सूरज" in question.lower():
            return ("☀️ सूरज पूर्व में उगता है क्योंकि पृथ्वी पश्चिम से पूर्व की दिशा में घूमती है। "
                    "इसलिए हमें सूरज पूर्व दिशा से उगता हुआ दिखता है।\n\n"
                    "**Science:** Earth's rotation direction causes this phenomenon.")
        
        elif "earth" in question.lower() or "पृथ्वी" in question.lower():
            return ("🌍 Earth एक oblate spheroid shape की है, जिसका मतलब है कि poles थोड़े flat हैं। "
                    "ये अपने axis पर 24 घंटे में rotate करती है और sun के चारों ओर 365 दिनों में revolution करती है।\n\n"
                    "**Facts:** Diameter: 12,742 km | Age: 4.5 billion years")
        
        elif "calculate" in question.lower() or "गणना" in question.lower():
            return ("🧮 Calculation के लिए, कृपया specific numbers और operation बताएं। "
                    "जैसे: '15 और 25 को जोड़ो' या '100 का 20% कितना होता है?'")
        
        elif "how" in question.lower() or "कैसे" in question.lower():
            return ("🔍 ये एक process-related question है। "
                    "कृपया थोड़ा और details दें ताकि मैं step-by-step explanation दे सकूं।")
        
        elif "why" in question.lower() or "क्यों" in question.lower():
            return ("💡 ये एक reasoning question है। "
                    "मैं underlying causes और principles explain कर सकती हूं। "
                    "कृपया specific topic बताएं।")

        else:
            return (f"🤔 Veilla ने सोचा और पाया कि '{question}' के लिए कोई specific reasoning नहीं मिली। "
                    "कृपया थोड़ा detail में बताएं ताकि मैं बेहतर answer दे सकूं।\n\n"
                    "**मैं इन topics में help कर सकती हूं:**\n"
                    "• Weather information\n"
                    "• Scientific explanations\n"
                    "• Logical reasoning\n"
                    "• Basic calculations")

    except Exception as e:
        logger.exception("❌ Reasoning process में error आया:")
        return f"⚠️ Error: Veilla फिलहाल reasoning नहीं कर पा रही है ({e})"