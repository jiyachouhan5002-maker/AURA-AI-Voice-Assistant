
from flask import Flask, render_template, request, jsonify
import datetime
import wikipedia
import webbrowser
import ast
import operator
from database import create_table, save_message, get_history, clear_history
from urllib.parse import quote

app = Flask(__name__)
create_table()
# Safe calculator operations
operators = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow
}


def calculate(expression):
    try:
        tree = ast.parse(expression, mode="eval")

        def evaluate(node):
            if isinstance(node, ast.Expression):
                return evaluate(node.body)

            if isinstance(node, ast.Constant) and type(node.value) in (int, float):
                return node.value

            if isinstance(node, ast.BinOp) and type(node.op) in operators:
                return operators[type(node.op)](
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


def get_reply(message):
    command = message.lower().strip()

    # Greetings
    if command in ["hello", "hi", "hey"]:
        return "Hello! How can I help you today?"

    # Time
    if "time" in command:
        return "The current time is " + datetime.datetime.now().strftime("%I:%M %p")

    # Date
    if "date" in command:
        return "Today's date is " + datetime.datetime.now().strftime("%d %B %Y")

    # Calculator
    if command.startswith("calculate "):
        expression = message[9:].strip()
        return calculate(expression)

    # Google Search
    if command.startswith("search "):
        query = message[7:].strip()

        if query:
            search_url = "https://www.google.com/search?q=" + quote(query)
            webbrowser.open(search_url)
            return "I opened a Google search for " + query

        return "Please enter something to search."

    # Wikipedia Questions
    if command.startswith(("what is ", "who is ", "tell me about ")):
        try:
            prefixes = ["what is ", "who is ", "tell me about "]
            query = message.strip()

            for prefix in prefixes:
                if command.startswith(prefix):
                    query = message[len(prefix):].strip()
                    break

            # Correct Python programming language page
            if query.lower() in [
                "python",
                "python language",
                "python programming",
                "python programming language"
            ]:
                query = "Python (programming language)"

            return wikipedia.summary(
                query,
                sentences=3,
                auto_suggest=False
            )

        except wikipedia.exceptions.DisambiguationError:
            return "This topic has multiple meanings. Please add more details."

        except wikipedia.exceptions.PageError:
            return "Sorry, I could not find this topic on Wikipedia."

        except Exception:
            return "Sorry, I could not fetch information right now."

    return (
        "I can help with greetings, time, date, calculations, "
        "Google search and Wikipedia questions."
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    message = data.get("message", "").strip()

    if not message:
        return jsonify({
            "reply": "Please enter a message.",
            "speak": False
        })

    reply = get_reply(message)

    # Save conversation in SQLite database
    save_message(message, reply)

    return jsonify({
        "reply": reply,
        "speak": True
    })
    data = request.get_json()
    message = data.get("message", "").strip()

    if not message:
        return jsonify({
            "reply": "Please enter a message.",
            "speak": False
        })

    reply = get_reply(message)

    return jsonify({
        "reply": reply,
        "speak": True
    })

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


@app.route("/clear-history", methods=["DELETE"])
def delete_history():
    clear_history()

    return jsonify({
        "message": "Chat history cleared successfully!"
    })

if __name__ == "__main__":
    app.run(debug=True)
