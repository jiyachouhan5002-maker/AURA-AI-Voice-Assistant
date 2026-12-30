
import subprocess
import webbrowser
import wikipedia
import datetime
import speech_recognition as sr
import pyttsx3
from urllib.parse import quote


# Wikipedia configuration
wikipedia.set_user_agent(
    "VoiceCommandAssistant/1.0 (Python student project)"
)


# Text-to-speech engine
engine = pyttsx3.init()

# Current command for conversation history
current_command = None


# Set command before processing
def set_current_command(command):
    global current_command
    current_command = command


# Voice input
def listen():
    recognizer = sr.Recognizer()

    recognizer.energy_threshold = 300
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 0.8

    with sr.Microphone() as source:
        print("\nListening... Speak something!")
        recognizer.adjust_for_ambient_noise(source, duration=1)

        try:
            audio = recognizer.listen(
                source,
                timeout=5,
                phrase_time_limit=8
            )

            text = recognizer.recognize_google(
                audio,
                language="en-IN"
            )

            print("You said:", text)
            return text

        except sr.WaitTimeoutError:
            print("No speech detected.")
            return ""

        except sr.UnknownValueError:
            print("Sorry, I could not understand.")
            return ""

        except sr.RequestError as e:
            print("Speech Recognition Error:", e)
            return ""


# Voice output and automatic history saving
def speak(text):
    global current_command

    print("\nAssistant:", text)

    if current_command is not None:
        try:
            with open("history.txt", "a", encoding="utf-8") as file:

                timestamp = datetime.datetime.now().strftime(
                    "%d-%m-%Y %I:%M:%S %p"
                )

                file.write("\nDate & Time: " + timestamp + "\n")
                file.write("You: " + current_command + "\n")
                file.write("Assistant: " + str(text) + "\n")
                file.write("-" * 40 + "\n")

        except OSError as e:
            print("History Saving Error:", e)

        current_command = None

    engine.say(text)
    engine.runAndWait()


# Current time
def get_time():
    current_time = datetime.datetime.now().strftime("%I:%M %p")
    speak("The current time is " + current_time)


# Current date
def get_date():
    current_date = datetime.datetime.now().strftime("%d %B %Y")
    speak("Today's date is " + current_date)


# Wikipedia question answering
def search_wikipedia(query):
    query = query.strip()

    if not query:
        speak("Please tell me the topic you want to know about.")
        return

    try:
        print("\nSearching Wikipedia...")

        if query.lower() in [
            "python",
            "python language",
            "python programming"
        ]:
            query = "Python (programming language)"

        search_results = wikipedia.search(query, results=5)

        if not search_results:
            speak("Sorry, I could not find this topic.")
            return

        for page_title in search_results:
            try:
                result = wikipedia.summary(
                    page_title,
                    sentences=3,
                    auto_suggest=False
                )

                speak(result)
                return

            except wikipedia.exceptions.DisambiguationError:
                continue

            except wikipedia.exceptions.PageError:
                continue

        speak("Sorry, no suitable answer was found.")

    except Exception as e:
        print("Wikipedia Error:", repr(e))
        speak("Sorry, Wikipedia search is temporarily unavailable.")


# Google search
def search_google(query):
    if not query.strip():
        speak("Please tell me what you want to search.")
        return

    url = "https://www.google.com/search?q=" + quote(query)
    webbrowser.open(url)

    speak("I have opened Google search results.")


# Open calculator
def open_calculator():
    try:
        subprocess.Popen("calc.exe")
        speak("Opening calculator.")

    except Exception as e:
        print("Calculator Error:", e)
        speak("Sorry, I could not open the calculator.")

def show_history():
    try:
        with open("history.txt", "r", encoding="utf-8") as file:
            history = file.read()

        if history.strip():
            print("\n========== CONVERSATION HISTORY ==========")
            print(history)
            print("==========================================")
            speak("Here is your conversation history.")
        else:
            speak("Your conversation history is empty.")

    except FileNotFoundError:
        speak("History file does not exist yet.")

    except OSError as e:
        print("History Reading Error:", e)
        speak("Sorry, I could not read the conversation history.")


def clear_history():
    confirmation = input(
        "\nAre you sure you want to clear conversation history? (yes/no): "
    ).strip().lower()

    if confirmation in ["yes", "y"]:
        try:
            with open("history.txt", "w", encoding="utf-8") as file:
                file.write("")

            speak("Conversation history has been cleared.")

        except OSError as e:
            print("History Clearing Error:", e)
            speak("Sorry, I could not clear the history.")

    elif confirmation in ["no", "n"]:
        speak("Okay, conversation history has been kept.")

    else:
        speak("Invalid choice. History has not been cleared.")
