import os
from flask import Flask, flash, redirect, render_template, request, session, jsonify
from flask_session import Session
from flask_cors import CORS  # Enable CORS for React frontend

app = Flask(__name__)
CORS(app)  # Allow cross-origin requests

messages = []  # Simple message store

#@app.route("/", methods=["GET"])
#def index():
#    return render_template("index.html", messages=messages)

# New API route to fetch messages
@app.route("/response", methods=["GET"])
def get_messages():
    return jsonify({"messages": messages})

# New API route to receive messages
@app.route("/query", methods=["POST"])
def receive_message():
    data = request.form
    message = data.get("message")
    if message:
        print(message)
        messages.append(message)
    return jsonify({"status": "success", "messages": "messages"})

if __name__ == "__main__":
    app.run(debug=True)