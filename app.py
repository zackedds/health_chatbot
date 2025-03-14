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

# New API route to receive messages
@app.route("/query", methods=["POST"])
def getApiResponse():
    data = request.form
    query = data.get("query")
    if query:
        queries.append(query)
    result = process_query_and_format_result(query)
    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)