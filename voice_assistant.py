"""
voice_assistant.py
A simple voice assistant using:
- SpeechRecognition (for microphone input)
- pyttsx3 (for text-to-speech)
- wikipedia, pyjokes, requests, wolframalpha (optional)
"""

import speech_recognition as sr
import pyttsx3
import datetime
import wikipedia
import webbrowser
import pyjokes
import requests
import sys

# Optional: WolframAlpha (for math/factual queries)
try:
    import wolframalpha
except Exception:
    wolframalpha = None

# ----------------- Configuration -----------------
WOLFRAM_APP_ID = ""          # <-- Put your wolframalpha AppID here (optional)
OPENWEATHER_API_KEY = ""     # <-- Put your OpenWeatherMap API key here (optional)
VOICE_RATE = 160             # speech rate (words per minute)
LANGUAGE = "en"              # language for recognition if needed
# -------------------------------------------------

# Initialize TTS engine
engine = pyttsx3.init()
engine.setProperty("rate", VOICE_RATE)
voices = engine.getProperty("voices")
# choose a voice (0 / 1 etc) - change index if you want a different voice
if voices:
    engine.setProperty("voice", voices[0].id)


def speak(text: str):
    """Speak out loud and print to console."""
    print("Assistant:", text)
    engine.say(text)
    engine.runAndWait()


def take_command(timeout=6, phrase_time_limit=8):
    """
    Listen from microphone and return recognized text.
    Returns None on failure.
    """
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.adjust_for_ambient_noise(source, duration=0.7)
        try:
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except sr.WaitTimeoutError:
            print("No speech detected (timeout).")
            return None

    try:
        print("Recognizing...")
        text = r.recognize_google(audio, language=LANGUAGE)
        print("You:", text)
        return text.lower()
    except sr.UnknownValueError:
        print("Could not understand audio.")
        return None
    except sr.RequestError as e:
        print(f"Could not request results; {e}")
        return None


def wish_me():
    hour = datetime.datetime.now().hour
    if 5 <= hour < 12:
        speak("Good morning!")
    elif 12 <= hour < 17:
        speak("Good afternoon!")
    elif 17 <= hour < 22:
        speak("Good evening!")
    else:
        speak("Hello!")
    speak("I am your assistant. How can I help you today?")


def tell_time():
    now = datetime.datetime.now().strftime("%I:%M %p")
    speak(f"The time is {now}")


def tell_date():
    today = datetime.date.today().strftime("%A, %B %d, %Y")
    speak(f"Today is {today}")


def search_wikipedia(query):
    try:
        speak("Searching Wikipedia...")
        summary = wikipedia.summary(query, sentences=2, auto_suggest=False)
        speak(summary)
    except Exception as e:
        print("Wikipedia error:", e)
        speak("Sorry, I couldn't find that on Wikipedia.")


def get_weather(city):
    if not OPENWEATHER_API_KEY:
        speak("Weather feature is not configured. No API key provided.")
        return
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}&units=metric"
        resp = requests.get(url, timeout=6)
        data = resp.json()
        if data.get("cod") != 200:
            speak(f"Could not get weather for {city}.")
            return
        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        speak(f"The current temperature in {city} is {temp}°C with {desc}.")
    except Exception as e:
        print("Weather error:", e)
        speak("Sorry, I couldn't fetch the weather right now.")


def ask_wolfram(query):
    if not WOLFRAM_APP_ID or (wolframalpha is None):
        speak("WolframAlpha is not configured.")
        return None
    try:
        client = wolframalpha.Client(WOLFRAM_APP_ID)
        res = client.query(query)
        answer = next(res.results).text
        return answer
    except Exception as e:
        print("WolframAlpha error:", e)
        return None


def main():
    speak("Starting assistant.")
    wish_me()

    while True:
        command = take_command()
        if not command:
            speak("I didn't catch that. Please say that again.")
            continue

        # Exit
        if "exit" in command or "quit" in command or "stop" in command or "bye" in command:
            speak("Goodbye! Have a great day.")
            break

        # Greetings
        if "hello" in command or "hi" in command:
            speak("Hello! How are you?")

        # Time and date
        elif "time" in command:
            tell_time()
        elif "date" in command or "day" in command:
            tell_date()

        # Wikipedia search
        elif "wikipedia" in command:
            # eg. "search wikipedia for python programming"
            query = command.replace("wikipedia", "").replace("search", "").replace("for", "").strip()
            if not query:
                speak("What should I search on Wikipedia?")
                q2 = take_command()
                if q2:
                    search_wikipedia(q2)
            else:
                search_wikipedia(query)

        # Open website
        elif "open youtube" in command:
            speak("Opening YouTube")
            webbrowser.open("https://www.youtube.com")
        elif "open google" in command:
            speak("Opening Google")
            webbrowser.open("https://www.google.com")

        # Weather
        elif "weather" in command:
            # user can say "weather in delhi"
            parts = command.split()
            if "in" in parts:
                city = " ".join(parts[parts.index("in") + 1:])
                if city:
                    get_weather(city)
                else:
                    speak("Please specify the city name.")
            else:
                # ask for city
                speak("Which city do you want the weather for?")
                c = take_command()
                if c:
                    get_weather(c)

        # Joke
        elif "joke" in command:
            joke = pyjokes.get_joke()
            speak(joke)

        # WolframAlpha for math/facts
        elif "calculate" in command or "what is" in command or "who is" in command:
            # try wolfram first
            answer = ask_wolfram(command)
            if answer:
                speak(answer)
            else:
                # fallback to wikipedia or web search
                speak("I couldn't get a precise answer from WolframAlpha.")
                # Try a simple wikipedia lookup
                try:
                    search_wikipedia(command)
                except:
                    speak("Sorry, I don't know the answer to that.")

        # Search the web
        elif "search" in command and "for" in command:
            # e.g., "search for how to make pancakes"
            query = command.split("for", 1)[1].strip()
            if query:
                speak(f"Searching the web for {query}")
                webbrowser.open(f"https://www.google.com/search?q={requests.utils.requote_uri(query)}")
            else:
                speak("What do you want me to search for?")

        # Fallback: open a web search
        else:
            speak("I can try to search the web for that. Do you want me to search online? Say yes or no.")
            ans = take_command()
            if ans and ("yes" in ans or "yeah" in ans or "sure" in ans):
                webbrowser.open(f"https://www.google.com/search?q={requests.utils.requote_uri(command)}")
            else:
                speak("Okay, I won't search.")

    # Clean up
    speak("Shutting down.")
    engine.stop()
    sys.exit(0)


if __name__ == "__main__":
    main()
