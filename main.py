
from assistant import (
    listen,
    speak,
    get_time,
    get_date,
    search_wikipedia,
    search_google,
    open_calculator,
    set_current_command,
    show_history,
    clear_history
)


speak("Hello! I am your Voice Command Assistant.")

while True:

    print("\nChoose input method:")
    print("1. Voice")
    print("2. Type")
    print("3. Exit")

    choice = input("Enter your choice (1/2/3): ").strip()

    if choice == "3":
        set_current_command("Exit")
        speak("Goodbye! Have a nice day.")
        break

    elif choice == "1":
        command = listen()

    elif choice == "2":
        command = input("Type your command: ")

    else:
        print("Invalid choice. Please select 1, 2 or 3.")
        continue

    if not command:
        continue

    command = command.lower().strip().rstrip("?.!, ")

    set_current_command(command)

    # Exit command
    if command in ["exit", "stop", "quit", "goodbye", "bye"]:
        speak("Goodbye! Have a nice day.")
        break

    # Show conversation history
    elif command in ["show history", "history", "view history"]:
        show_history()

    elif command in ["clear history", "delete history"]:
         clear_history()

    # Greeting
    elif command in ["hello", "hi", "hey"]:
        speak("Hello! How can I help you?")

    # Time
    elif "time" in command:
        get_time()

    # Date
    elif "date" in command:
        get_date()

    # Calculator
    elif "calculator" in command:
        open_calculator()

    # Google search
    elif command.startswith("search"):
        query = command.replace("search", "", 1).strip()
        search_google(query)

    # Questions
    elif any(word in command for word in [
        "what is", "what are", "tell me about",
        "explain", "who is", "who was",
        "define", "how does", "how do",
        "why is", "why does"
    ]):

        question_words = [
            "tell me about", "what are", "what is",
            "who is", "who was", "explain",
            "define", "how does", "how do",
            "why is", "why does"
        ]

        topic = command

        for word in question_words:
            if topic.startswith(word):
                topic = topic[len(word):].strip()
                break

        if topic:
            search_wikipedia(topic)
        else:
            speak("Please tell me the topic.")

    else:
        speak("Sorry, I don't know this command yet.")
