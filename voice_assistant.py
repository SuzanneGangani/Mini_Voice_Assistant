import tkinter as tk
import threading
import speech_recognition as sr
import webbrowser
import os
import subprocess
import requests
from datetime import datetime
import time

# ---- Windows TTS (pywin32 required) ----
try:
    import win32com.client
except ImportError:
    raise SystemExit("Missing dependency: pip install pywin32")

speaker = win32com.client.Dispatch("SAPI.SpVoice")

# ---------------- SPEAK FUNCTION ----------------
def speak(text: str):
    """Speak out loud and show in GUI."""
    output_box.config(state="normal")
    output_box.insert(tk.END, f"Assistant 🤖: {text}\n")
    output_box.config(state="disabled")
    output_box.see(tk.END)
    time.sleep(0.5)  # little delay for natural response
    speaker.Speak(text)

# ---------------- RECOGNIZER ----------------
recognizer = sr.Recognizer()
language_choice = "en"  # default English
conversation_active = False  # Track if in conversation mode

def listen(lang="en-IN") -> str:
    """Listen and return recognized text."""
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.6)
        try:
            audio = recognizer.listen(source, timeout=6, phrase_time_limit=6)
        except sr.WaitTimeoutError:
            return ""
    try:
        return recognizer.recognize_google(audio, language=lang).lower().strip()
    except:
        return ""

# ---------------- WEATHER ----------------
def get_weather(city: str, lang="en"):
    """Fetch weather using OpenWeatherMap API."""
    API_KEY = "your_api_key_here"  # replace with real API key
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric&lang={lang}"
    try:
        response = requests.get(url)
        data = response.json()
        if data["cod"] != 200:
            return "Sorry, I couldn't fetch the weather."
        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        return f"{city} ka taapmaan {temp}°C hai, aur mausam {desc} hai." if lang == "hi" else \
               f"The current temperature in {city} is {temp}°C with {desc}."
    except:
        return "Sorry, I couldn't fetch the weather right now."

# ---------------- HANDLE COMMANDS ----------------
def handle_command(cmd: str):
    global language_choice, conversation_active

    if not cmd:
        return

    # Print user command in GUI
    output_box.config(state="normal")
    output_box.insert(tk.END, f"📝 You said: {cmd}\n")
    output_box.config(state="disabled")
    output_box.see(tk.END)

    # Language switch
    if "switch to hindi" in cmd:
        language_choice = "hi"
        speak("Ab main Hindi mein baat karoonga.")
        return
    if "switch to english" in cmd:
        language_choice = "en"
        speak("I will now speak in English.")
        return

    # Exit conversation
    if any(x in cmd for x in ("exit", "quit", "stop", "bye")):
        speak("Goodbye!" if language_choice == "en" else "Alvida!")
        conversation_active = False
        return

    # Time & Date
    if "time" in cmd or "samay" in cmd:
        speak(f"The time is {datetime.now().strftime('%I:%M %p')}" if language_choice=="en"
              else f"Samay hai {datetime.now().strftime('%I:%M %p')}")
        return
    if "date" in cmd or "din" in cmd:
        speak(f"Today is {datetime.now().strftime('%A, %B %d, %Y')}" if language_choice=="en"
              else f"Aaj {datetime.now().strftime('%A, %d %B %Y')} hai")
        return

    # Greetings
    if "hello" in cmd or "namaste" in cmd:
        speak("Hello! How are you?" if language_choice=="en" else "Namaste! Aap kaise ho?")
        return
    if "how are you" in cmd or "kaise ho" in cmd:
        speak("I am doing great, how about you?" if language_choice=="en"
              else "Main accha hoon! Aap kaise ho?")
        return
    if "joke" in cmd or "mazaak" in cmd:
        speak("Why don’t skeletons fight? They don’t have the guts!" if language_choice=="en"
              else "Ek mazaak suno! Teacher: Tum late kyon aaye? Student: Sir ghanti nahi baji!")
        return

    # Web / Apps
    if "open youtube" in cmd:
        webbrowser.open("https://youtube.com"); speak("Opening YouTube."); return
    if "open google" in cmd:
        webbrowser.open("https://google.com"); speak("Opening Google."); return
    if "open gmail" in cmd:
        webbrowser.open("https://mail.google.com"); speak("Opening Gmail."); return
    if "open notepad" in cmd:
        os.system("notepad"); speak("Opening Notepad."); return
    if "open calculator" in cmd:
        subprocess.Popen("calc.exe"); speak("Opening Calculator."); return
    if "open explorer" in cmd:
        subprocess.Popen("explorer"); speak("Opening File Explorer."); return

    # Weather
    if "weather" in cmd or "mausam" in cmd:
        city = "Delhi"
        speak(get_weather(city, "hi" if language_choice=="hi" else "en"))
        return

    # Fallback
    speak("Sorry, I don't know that command yet." if language_choice=="en"
          else "Mujhe samajh nahi aaya.")

# ---------------- BACKGROUND LISTENER ----------------
def background_listener():
    global conversation_active
    while True:
        if not conversation_active:
            # Wait for wake word
            text = listen("en-IN")
            if "alexa" in text:
                conversation_active = True
                speak("Yes, I’m listening..." if language_choice=="en"
                      else "Ji, boliye...")
        else:
            # Inside conversation
            command = listen("hi-IN" if language_choice=="hi" else "en-IN")
            handle_command(command)

# ---------------- GUI ----------------
root = tk.Tk()
root.title("Alexa Lite (Wake Word + Conversation)")
root.geometry("650x450")
root.configure(bg="#1c1c1c")

title_label = tk.Label(root, text="🎙️ Alexa Lite (Say 'Alexa' to wake, 'Stop' to exit conversation)", 
                       font=("Arial", 14, "bold"), bg="#1c1c1c", fg="cyan")
title_label.pack(pady=10)

output_box = tk.Text(root, wrap="word", width=75, height=22, 
                     font=("Consolas", 11), bg="#2b2b2b", fg="white")
output_box.pack(padx=10, pady=10)
output_box.config(state="disabled")

# Start background listener in thread
threading.Thread(target=background_listener, daemon=True).start()

speak("Hello! Say Alexa to start talking to me.")
root.mainloop()
