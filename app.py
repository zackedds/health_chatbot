import os
import sqlite3
from flask import Flask, flash, redirect, render_template, request, session, jsonify
from flask_session import Session
from flask_cors import CORS  # Enable CORS for React frontend, this lets us connect with React
from faiss_and_LLM_for_backend.FAISS_LLM_interface_prompted import process_query_and_format_result

"""
TODO:
- Add a API route to fetch previous entries from history and fill the chatbox
- Provide suggestions for the user based on previous responses 
- Add potential debugging or data logging routes so that the user can see their chat history and trends
- Allow auto-redirection based on responses (i.e. redirecting to a specific page the user requested)
"""

app = Flask(__name__)
CORS(app)  # Allow cross-origin requests with React

queries = []  # Simple message store. This is local and not very useful

# Configure session to use filesystem (if we wanted to scale, could use Redis)
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

DATABASE = "queries_responses.db"

def init_db():
    #Create the queries table if it doesn't already exist
    # Called at the end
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

    # Adds to local store, but not very useful
    if query:
        queries.append(query)
    
    # Retrieve conversation history or init if it doesn't exist
    conversation_history = session.get("conversation_history", [])

    # Main connection to FAISS LLM
    result, result_dict = process_query_and_format_result(query, conversation_history=conversation_history)

    # Update conversation history and session info
    conversation_history.append({"query": query, "response": result_dict["model_response"]})
    session["conversation_history"] = conversation_history

    # Insert the query and response into the database
    # Raw SQL commands, not very safe or robust
    with sqlite3.connect(DATABASE) as conn:
        c = conn.cursor()
        c.execute("INSERT INTO queries (query, response) VALUES (?, ?)", (query, result))
        conn.commit()

        last_inserted_id = c.lastrowid
        
        # Quick test by selecting the query we just inserted
        c.execute("SELECT id, query, response, timestamp FROM queries WHERE id = ?", (last_inserted_id,))
        inserted_row = c.fetchone()
        
        print("Just inserted row:", inserted_row)


    return jsonify(result)

# Initialize database and run app if the file is ran as 'python app.py'
init_db()
if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5050, debug=True)