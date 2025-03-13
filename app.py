import os
from flask import Flask, flash, redirect, render_template, request, session, jsonify
from flask_session import Session
from flask_cors import CORS  # Enable CORS for React frontend
from faiss_and_LLM_for_backend.FAISS_LLM_interface_prompted import process_query_and_format_result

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

@app.route('/query_api', methods=['POST'])
def query_api():
    data = request.get_json()
    query = data.get('query')
    if not query:
        return jsonify({"error": "No query provided"}), 400

    result = process_query_and_format_result(query)
    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)