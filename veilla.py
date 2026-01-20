# veilla.py  (COPY-PASTE THIS OVER YOUR EXISTING FILE)
import speech_recognition as sr
import pyttsx3
import requests
import json
import re
import webbrowser
import os
import subprocess
import datetime
import threading
from langdetect import detect
from gtts import gTTS
from playsound import playsound
import tempfile
from tkinter import Tk, Label
from PIL import Image, ImageTk, ImageSequence

# === CONFIGURATION (keep your keys) ===
DEEPSEEK_API_KEY = "sk-37504c849fd44deaac0ec7ae230afbd1"
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
SERP_API_KEY = "f4e2c40724716d5c7dac9fb8717da4sdffsf7046fb9128683222909e87c44f"

# === Initialize TTS Engine ===
engine = pyttsx3.init('sapi5')
engine.setProperty("rate", 180)

# choose voice index that works on your machine
voices = engine.getProperty('voices')
for index, voice in enumerate(voices):
    print(index, voice.name)
# set a default voice index (change if needed)
try:
    engine.setProperty("voice", voices[2].id)
except Exception:
    engine.setProperty("voice", voices[0].id)

# Recognizer & interrupt
recognizer = sr.Recognizer()
interrupt_event = threading.Event()


# === Background stop listener (keeps listening for "veilla stop") ===
def persistent_interruption_listener():
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source)
        while True:
            try:
                audio = recognizer.listen(source, timeout=2, phrase_time_limit=3)
                said = recognizer.recognize_google(audio)
                if "veilla stop" in said.lower():
                    interrupt_event.set()
                    engine.stop()
            except (sr.WaitTimeoutError, sr.UnknownValueError):
                continue
            except Exception as e:
                print("🎧 Listener Error:", e)

threading.Thread(target=persistent_interruption_listener, daemon=True).start()


# === Detect language (hi/mr/en) ===
def detect_language(text):
    try:
        lang = detect(text)
        if lang.startswith("hi"):
            return "hi"
        elif lang.startswith("mr"):
            return "mr"
        else:
            return "en"
    except:
        return "en"


# === Speak (multilingual) ===
def speak(text, user_lang="auto", allow_interruption=True):
    interrupt_event.clear()
    try:
        if user_lang == "auto":
            user_lang = detect_language(text)

        print(f"[Veilla speaking in {user_lang}] → {text}")

        if user_lang in ["hi", "mr"]:
            # use gTTS for Hindi/Marathi (realistic)
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
                temp_path = fp.name
            tts = gTTS(text=text, lang=user_lang, slow=False)
            tts.save(temp_path)
            playsound(temp_path)
            try:
                os.remove(temp_path)
            except:
                pass
        else:
            # English using pyttsx3 — chunked so interruption works
            if not allow_interruption:
                engine.say(text)
                engine.runAndWait()
                return
            words = text.split()
            chunk = ""
            for word in words:
                if interrupt_event.is_set():
                    break
                chunk += word + " "
                if len(chunk) > 100 or word == words[-1]:
                    engine.say(chunk)
                    engine.runAndWait()
                    chunk = ""
    except Exception as e:
        print("❌ TTS Error:", e)


# === Listen ===
def listen(timeout=5, phrase_time_limit=5):
    with sr.Microphone() as source:
        # reduce false timeouts by short ambient adjustment
        recognizer.adjust_for_ambient_noise(source, duration=0.8)
        try:
            print("🎤 Listening...")
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            # Use language hint hi-IN because user mostly uses Hindi/Marathi/English
            text = recognizer.recognize_google(audio, language="hi-IN")
            print(f"You said: {text}")
            return text
        except sr.WaitTimeoutError:
            print("⏱️ Listening timed out.")
            return None
        except sr.UnknownValueError:
            print("❌ Could not understand audio.")
            return None
        except sr.RequestError as e:
            print(f"❌ Request Error: {e}")
            return None


# === Clean AI Response ===
def clean_response(text):
    text = re.sub(r'\\n|\n', ' ', text)
    text = re.sub(r'[*_`#>\[\]{}|]', '', text)
    text = re.sub(r'\s{2,}', ' ', text)
    return text.strip()


# === Faster Google search ===
def google_search(query):
    """Fast search with timeout"""
    try:
        # Use your working veilla_google_search.py but with timeout
        from veilla_google_search import google_search as gs
        import asyncio
        
        # Set timeout to 3 seconds only
        search_result = asyncio.wait_for(gs(query), timeout=3.0)
        
        if search_result and "No results" not in search_result:
            lines = search_result.split('\n')
            snippets = [line for line in lines if '—' in line and len(line) > 10]
            return snippets[:2] if snippets else [f"Info about {query}"]
        
        return [f"Search results for {query}"]
        
    except asyncio.TimeoutError:
        print("⏱️ Search timeout - using fallback")
        return [f"Information about {query}"]
    except Exception as e:
        print(f"❌ Search error: {e}")
        return [f"According to available info about {query}"]

# === Faster DeepSeek chat ===
def chat_with_deepseek(prompt, direct=False):
    """Fast AI response with shorter timeout"""
    sys_msg = "You are Veilla - fast, concise multilingual assistant. Answer directly in user's language."
    if direct:
        sys_msg += " Give direct answer even if uncertain."

    headers = {"Authorization": f"Bearer {DEEPSEEK_API_KEY}", "Content-Type": "application/json"}
    data = {
        "model": "deepseek/deepseek-r1-zero:free",
        "messages": [
            {"role": "system", "content": sys_msg},
            {"role": "user", "content": f"Q: {prompt['question']}"}  # Shorter context
        ],
        "temperature": 0.1,
        "max_tokens": 300,  # Shorter responses
        "stream": False
    }
    try:
        # Shorter timeout - 8 seconds
        res = requests.post(DEEPSEEK_API_URL, headers=headers, json=data, timeout=8)
        if res.status_code == 200:
            ans = res.json().get("choices", [{}])[0].get("message", {}).get("content", "")
            return clean_response(ans)
    except requests.exceptions.Timeout:
        print("⏱️ AI API timeout")
        return "I'm taking too long to respond. Please try again."
    except Exception as e:
        print(f"AI error: {e}")
    return None

# === Faster RAG response ===
def rag_response(user_question):
    """Fast response with fallbacks"""
    print(f"⚡ Fast processing: {user_question}")
    
    # Step 1: Try direct AI first (fastest)
    prompt = {"context": "User asked a question", "question": user_question}
    direct_answer = chat_with_deepseek(prompt, direct=True)
    
    if direct_answer:
        return direct_answer
    
    # Step 2: If direct fails, try with search (slower)
    try:
        snippets = google_search(user_question)
        context = " ".join(snippets[:2]) if snippets else "No additional context"
        prompt = {"context": context, "question": user_question}
        
        answer = chat_with_deepseek(prompt, direct=True)
        return answer if answer else "I couldn't find a good answer right now."
        
    except Exception as e:
        return f"I'll help with: {user_question}. For details please check online."
    
# === Execute / open apps & app-specific shortcuts ===
def perform_task(command):
    """
    Handles simple system tasks like opening apps or websites.
    Returns True if performed, else False.
    """
    try:
        cmd = command.lower()

        # Basic web apps
        if "open youtube" in cmd or "youtube kholo" in cmd or "youtube" == cmd.strip():
            webbrowser.open("https://www.youtube.com")
            speak("Opening YouTube.")
            return True

        if "search youtube" in cmd or "youtube search" in cmd:
            q = re.sub(r'.*youtube (search|search for)\s*', '', cmd).strip()
            if q:
                webbrowser.open(f"https://www.youtube.com/results?search_query={q}")
                speak(f"Searching YouTube for {q}")
                return True

        if "open whatsapp" in cmd or "whatsapp kholo" in cmd:
            # Try desktop whatsapp, fallback to web
            possible_paths = [
                os.path.expandvars(r"%USERPROFILE%\\AppData\\Local\\WhatsApp\\WhatsApp.exe"),
                os.path.expandvars(r"%USERPROFILE%\\AppData\\Local\\WhatsApp\\app-\\WhatsApp.exe")
            ]
            for p in possible_paths:
                if os.path.exists(p):
                    subprocess.Popen([p])
                    speak("Opening WhatsApp.")
                    return True
            # fallback
            webbrowser.open("https://web.whatsapp.com")
            speak("Opening WhatsApp Web.")
            return True

        # Generic: try to start an executable name (chrome, notepad, calc, etc.)
        exe_map = {
            "open chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "open notepad": "notepad.exe",
            "open calculator": "calc.exe",
            "open powepoint": "powerpnt.exe",
            "open powerpoint": "powerpnt.exe",
            "open word": "winword.exe",
            "open excel": "excel.exe",
            "open file explorer": "explorer.exe",
            "open settings": "ms-settings:"
        }
        for key, path in exe_map.items():
            if key in cmd:
                try:
                    if path.endswith(":"):
                        os.system(f"start {path}")
                    else:
                        subprocess.Popen([path])
                    speak(f"Opening {key.replace('open ', '')}.")
                    return True
                except Exception as e:
                    print("❌ Launch error:", e)
                    # fallback try generic start
                    try:
                        os.system(f'start "" "{key.replace("open ", "")}"')
                        return True
                    except:
                        pass

        # Shutdown / restart
        if "shutdown" in cmd:
            speak("Shutting down the system.")
            os.system("shutdown /s /t 1")
            return True
        if "restart" in cmd or "reboot" in cmd:
            speak("Restarting the system.")
            os.system("shutdown /r /t 1")
            return True

    except Exception as e:
        print("❌ perform_task error:", e)
    return False


# === MAIN LOOP (Wake Word Listening Mode) ===
def main():
    speak("Veilla is online and waiting for your command. Say 'Hey Veilla' to start.")
    
    while True:
        print("👂 Listening for wake word...")
        wake = listen(timeout=2, phrase_time_limit=3)
        if not wake:
            continue

        if "exit" in wake or "quit" in wake or "stop" in wake:
            speak("Goodbye, Aditya! Veilla shutting down.")
            break

        # 🔹 Wake-word detection
        if "hey veilla" in wake or "ok veilla" in wake or "hello veilla" in wake:
            speak("Yes Aditya, I'm listening...")
            print("🎤 Active listening...")

            text = listen(timeout=5, phrase_time_limit=8)
            if not text:
                speak("I didn't hear any command.")
                continue

            print(f"🧠 Command received: {text}")

            if perform_task(text):
                continue
            else:
                try:
                    # ✅ FIXED LINE - rag_response use karen
                    answer = rag_response(text)
                    if answer:
                        print("🧠 AI:", answer)
                        speak(answer)
                except Exception as e:
                    print(f"❌ Response error: {e}")
                    speak("I'm facing some issue getting the answer.")


if __name__ == "__main__":
    main()
    main()