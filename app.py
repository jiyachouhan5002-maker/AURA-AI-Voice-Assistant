```python
from flask import Flask, render_template, request, jsonify
import datetime
import wikipedia
import webbrowser
import ast
import operator
from database import create_table, save_message, get_history, clear_history
from urllib.parse import quote

app = Flask(__name__)

# Create database table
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

