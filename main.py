import speech_recognition as sr
import pyttsx3
import datetime
import wikipedia
import webbrowser
import tkinter as tk
import threading
import queue

# ---------------------- Initialization ----------------------
listener = sr.Recognizer()
engine = pyttsx3.init()
engine.setProperty('rate', 170)

# Thread-safe queue for speech
speech_queue = queue.Queue()
speech_lock = threading.Lock()

# ---------------------- GUI Setup --------------------------
root = tk.Tk()
root.title("AI Assistant")
root.geometry("500x600")
root.configure(bg="#1e1e1e")  # Dark background

# Fonts and colors
FONT_TEXT = ("Consolas", 12)
FONT_BUTTON = ("Helvetica", 14, "bold")
BG_CHAT = "#2b2b2b"
FG_CHAT = "#ffffff"
BTN_BG = "#4CAF50"
BTN_FG = "#ffffff"
BTN_HOVER = "#45a049"

# ---------------------- Chat Box ---------------------------
chat_box_frame = tk.Frame(root, bg=BG_CHAT, bd=2, relief=tk.RIDGE)
chat_box_frame.pack(padx=15, pady=(15,5), fill=tk.BOTH, expand=True)

chat_box = tk.Text(chat_box_frame, bg=BG_CHAT, fg=FG_CHAT, font=FONT_TEXT,
                   wrap=tk.WORD, bd=0, padx=10, pady=10, highlightthickness=0)
chat_box.pack(fill=tk.BOTH, expand=True)

# Scrollbar
scrollbar = tk.Scrollbar(chat_box_frame, command=chat_box.yview)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
chat_box['yscrollcommand'] = scrollbar.set

# ---------------------- Speech Function --------------------
def process_speech():
    while True:
        text = speech_queue.get()
        if text is None:
            break
        with speech_lock:
            engine.say(text)
            engine.runAndWait()
        speech_queue.task_done()

threading.Thread(target=process_speech, daemon=True).start()

def speak(text):
    chat_box.insert(tk.END, "Assistant: " + text + "\n\n", "assistant")
    chat_box.tag_config("assistant", foreground="#00ffff", font=("Consolas", 12, "bold"))
    chat_box.see(tk.END)
    speech_queue.put(text)

def show_user(text):
    chat_box.insert(tk.END, "You: " + text + "\n\n", "user")
    chat_box.tag_config("user", foreground="#ffcc00", font=("Consolas", 12, "italic"))
    chat_box.see(tk.END)

# ---------------------- Voice Input ------------------------
def take_command():
    try:
        with sr.Microphone() as source:
            chat_box.insert(tk.END, "Listening...\n", "listening")
            chat_box.tag_config("listening", foreground="#ff66cc")
            chat_box.see(tk.END)

            listener.adjust_for_ambient_noise(source, duration=1)
            audio = listener.listen(source, timeout=5, phrase_time_limit=6)

        command = listener.recognize_google(audio)
        command = command.lower()
        show_user(command)
        return command

    except:
        return ""

# ---------------------- Smart Answers ----------------------
def smart_answer(query):
    query_lower = query.lower()

    # Handle image requests
    if "image" in query_lower or "images" in query_lower or "show" in query_lower:
        search = query_lower.replace("show", "").replace("images", "").replace("image", "").strip()
        url = f"https://www.google.com/search?tbm=isch&q={search}"
        speak(f"Here are images of {search}")
        webbrowser.open(url)
        return None

    # Handle YouTube requests
    if "play" in query_lower:
        search = query_lower.replace("play", "").strip()
        url = f"https://www.youtube.com/results?search_query={search}"
        speak(f"Playing {search} on YouTube")
        webbrowser.open(url)
        return None

    # Handle search requests
    if "search" in query_lower:
        search = query_lower.replace("search", "").strip()
        url = f"https://www.google.com/search?q={search}"
        speak(f"Here are the search results for {search}")
        webbrowser.open(url)
        return None

    # Try Wikipedia
    try:
        result = wikipedia.summary(query, sentences=2)
        return result
    except wikipedia.exceptions.DisambiguationError as e:
        try:
            result = wikipedia.summary(e.options[0], sentences=2)
            return result
        except:
            pass
    except wikipedia.exceptions.PageError:
        pass
    except:
        pass

    # Fallback to Google
    url = f"https://www.google.com/search?q={query}"
    speak(f"I could not find an exact answer, so I opened Google for {query}")
    webbrowser.open(url)
    return None

# ---------------------- Assistant Logic --------------------
assistant_lock = threading.Lock()

def run_assistant():
    with assistant_lock:  # ensures one command at a time
        command = take_command()
        if command == "":
            speak("I didn't catch that. Please try again.")
            return

        # Greetings
        if "hello" in command or "hi" in command:
            speak("Hello! How can I assist you today?")
            return

        # Time
        elif "time" in command:
            current_time = datetime.datetime.now().strftime('%I:%M %p')
            speak(f"The time is {current_time}")
            return

        # Date
        elif "date" in command:
            current_date = datetime.datetime.now().strftime('%d %B %Y')
            speak(f"Today's date is {current_date}")
            return

        # Smart answers
        answer = smart_answer(command)
        if answer:
            speak(answer)

# ---------------------- Speak Button -----------------------
btn_frame = tk.Frame(root, bg="#1e1e1e")
btn_frame.pack(fill=tk.X, padx=15, pady=(0,15))

btn = tk.Button(btn_frame, text="🎤 Speak",
                command=lambda: threading.Thread(target=run_assistant).start(),
                font=FONT_BUTTON, bg=BTN_BG, fg=BTN_FG, activebackground=BTN_HOVER, bd=0,
                relief=tk.RAISED, padx=15, pady=10)
btn.pack(side=tk.BOTTOM, fill=tk.X)

# ---------------------- Run GUI ---------------------------
root.mainloop()