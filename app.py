
from flask import Flask, render_template, request, jsonify
import datetime
import wikipedia
import ast
import operator
from urllib.parse import quote
from zoneinfo import ZoneInfo

from database import (
    create_table,
    save_message,
    get_history,
    clear_history
)

app = Flask(__name__)
create_table()

# Safe calculator operators
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow
}


# Calculator function
def calculate(expression):
    try:
        tree = ast.parse(expression, mode="eval")

        def evaluate(node):
            if isinstance(node, ast.Expression):
                return evaluate(node.body)

            if isinstance(node, ast.Constant):
                if type(node.value) in (int, float):
                    return node.value

            if isinstance(node, ast.BinOp):
                operation = type(node.op)

                if operation in OPERATORS:
                    return OPERATORS[operation](
                        evaluate(node.left),
                        evaluate(node.right)
                    )

            if isinstance(node, ast.UnaryOp):
                if isinstance(node.op, ast.USub):
                    return -evaluate(node.operand)

                if isinstance(node.op, ast.UAdd):
                    return evaluate(node.operand)

            raise ValueError("Invalid calculation")

        return str(evaluate(tree))

    except Exception:
        return "Sorry, I could not calculate that."


# Wikipedia search function
def get_wikipedia_answer(query):
    try:
        wikipedia.set_lang("en")

        search_query = query.strip()

        if search_query.lower() in [
            "python",
            "python programming",
            "python programming language"
        ]:
            search_query = "Python programming language"

        results = wikipedia.search(search_query, results=8)

        print("WIKIPEDIA SEARCH RESULTS:", results)

        if not results:
            return None

        for title in results:
            if "python" in search_query.lower():
                if "programming language" not in title.lower():
                    continue

            try:
                page = wikipedia.page(
                    title,
                    auto_suggest=False
                )

                return wikipedia.summary(
                    page.title,
                    sentences=4,
                    auto_suggest=False
                )

            except (
                wikipedia.DisambiguationError,
                wikipedia.PageError
            ):
                continue

        return None

    except Exception as error:
        print("Wikipedia Error:", error)
        return None


# Main assistant function
def get_reply(message):
    command = message.lower().strip()

    # Greetings
    if command in ["hello", "hi", "hey"]:
        return "Hello! I am AURA AI. How can I help you?"

    # Indian time
    if "time" in command:
        current_time = datetime.datetime.now(
            ZoneInfo("Asia/Kolkata")
        ).strftime("%I:%M %p")

        return "The current time in India is " + current_time

    # Indian date
    if "date" in command:
        current_date = datetime.datetime.now(
            ZoneInfo("Asia/Kolkata")
        ).strftime("%d %B %Y")

        return "Today's date in India is " + current_date

    # Calculator
    if command.startswith("calculate "):
        expression = message[len("calculate "):].strip()
        return calculate(expression)

    # Google search
    if command.startswith("search "):
        query = message[len("search "):].strip()

        if not query:
            return "Please enter something to search."

        search_url = (
            "https://www.google.com/search?q=" + quote(query)
        )

        return "SEARCH_GOOGLE:" + search_url

    # Wikipedia question prefixes
    prefixes = [
        "what is ",
        "what are ",
        "who is ",
        "who are ",
        "tell me about ",
        "explain ",
        "define ",
        "how does ",
        "how do ",
        "why is "
    ]

    query = message.strip()
    question_found = False

    for prefix in prefixes:
        if command.startswith(prefix):
            query = message[len(prefix):].strip()
            question_found = True
            break

    if question_found and query:
        answer = get_wikipedia_answer(query)

        if answer:
            return answer

        return (
            "I could not find a suitable Wikipedia article. "
            "Try typing 'search " + query + "' to search Google."
        )

    # Default response
    return (
        "I am AURA AI. I can help with greetings, time, date, "
        "calculations, Google search and Wikipedia questions."
    )


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Chat API
@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}

    message = data.get("message", "")

    if not isinstance(message, str) or not message.strip():
        return jsonify({
            "reply": "Please enter a message.",
            "speak": False
        })

    message = message.strip()
    reply = get_reply(message)

    save_message(message, reply)

    return jsonify({
        "reply": reply,
        "speak": True
    })


# Chat history
@app.route("/history", methods=["GET"])
def history():
    records = get_history()

    chat_history = []

    for record in records:
        chat_history.append({
            "id": record[0],
            "user_message": record[1],
            "assistant_reply": record[2],
            "created_at": record[3]
        })

    return jsonify(chat_history)


# Clear chat history
@app.route("/clear-history", methods=["DELETE"])
def delete_history():
    clear_history()

    return jsonify({
        "message": "Chat history cleared successfully!"
    })


if __name__ == "__main__":
    app.run(debug=True)
