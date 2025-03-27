import os
import sqlite3
from flask import Flask, flash, redirect, render_template, request, session, jsonify
from flask_session import Session
from flask_cors import CORS  # Enable CORS for React frontend
#from faiss_and_LLM_for_backend.FAISS_LLM_interface_prompted import process_query_and_format_result

app = Flask(__name__)
CORS(app)  # Allow cross-origin requests

queries = []  # Simple message store

DATABASE = "queries_responses.db"

def init_db():
    #Create the queries table if it doesn't already exist
    with sqlite3.connect(DATABASE) as conn:
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS queries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT NOT NULL,
                response TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()

# New API route to receive messages
@app.route("/query", methods=["POST"])
def getApiResponse():
    data = request.form
    query = data.get("query")
    if query:
        queries.append(query)

    #result = process_query_and_format_result(query)
    result = "query retrieved"

    # Insert the query and response into the database
    with sqlite3.connect(DATABASE) as conn:
        c = conn.cursor()
        c.execute("INSERT INTO queries (query, response) VALUES (?, ?)", (query, result))
        conn.commit()

        last_inserted_id = c.lastrowid
        
        c.execute("SELECT id, query, response, timestamp FROM queries WHERE id = ?", (last_inserted_id,))
        inserted_row = c.fetchone()
        
        print("Just inserted row:", inserted_row)


    return jsonify(result)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)