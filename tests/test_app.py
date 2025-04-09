import os
import sqlite3
import pytest
from flask import json, session

import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import app, init_db, DATABASE

@pytest.fixture
def client():
    """Set up a test client for the Flask app."""
    app.config["TESTING"] = True
    app.config["DATABASE"] = DATABASE
    with app.test_client() as client:
        with app.app_context():
            init_db() 
        yield client

def test_database_initialization():
    """Test if the database initializes properly."""
    init_db()
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='queries'")
    table_exists = c.fetchone()
    conn.close()
    assert table_exists is not None, "Table 'queries' was not created"

def test_query_post(client, monkeypatch):
    """Test the /query endpoint with a non-empty query."""
    test_query = "What is McKinley Health Center?"

    def mock_process_query_and_format_result(query, conversation_history):
        return (f"Mock response for: {query}", {"model_response": f"Mock response for: {query}"})

    monkeypatch.setattr("app.process_query_and_format_result", mock_process_query_and_format_result)

    response = client.post("/query", data={"query": test_query})
    assert response.status_code == 200

    response_json = response.get_json()
    assert response_json == f"Mock response for: {test_query}", "Response does not match expected output"

    # Check if the query was stored in the database
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("SELECT query, response FROM queries ORDER BY id DESC LIMIT 1")
    row = c.fetchone()
    conn.close()
    assert row is not None, "No database row inserted"
    db_query, db_response = row
    assert db_query == test_query, "Query was not stored in the database"
    assert db_response == f"Mock response for: {test_query}", "Response was not stored correctly"

def test_query_post_empty(client, monkeypatch):
    """Test sending an empty query."""
    def mock_process_query_and_format_result(query, conversation_history):
        return ("Mock response", {"model_response": "Mock response"})

    monkeypatch.setattr("app.process_query_and_format_result", mock_process_query_and_format_result)

    response = client.post("/query", data={"query": ""})
    assert response.status_code == 200
    response_json = response.get_json()
    assert response_json == "Mock response", "Empty query response does not match expected output"

def test_cors_headers(client):
    """Test if CORS headers are present on OPTIONS requests."""
    response = client.options("/query")  # Send an OPTIONS request
    assert "Access-Control-Allow-Origin" in response.headers

def test_conversation_history(client, monkeypatch):
    """Test that conversation history is correctly maintained in the session."""

    def mock_process_query_and_format_result(query, conversation_history):
        return ("Response", {"model_response": "Response"})
    
    monkeypatch.setattr("app.process_query_and_format_result", mock_process_query_and_format_result)
    
    response1 = client.post("/query", data={"query": "What is McKinley Health Center?"})
    assert response1.status_code == 200

    with client.session_transaction() as sess:
        history = sess.get("conversation_history", [])
        assert len(history) == 1, "Conversation history should have one entry"
        assert history[0]["query"] == "What is McKinley Health Center?", "First conversation history query mismatch"
        assert history[0]["response"] == "Response", "First conversation history response mismatch"

    response2 = client.post("/query", data={"query": "What resources does McKinley provide?"})
    assert response2.status_code == 200

    with client.session_transaction() as sess:
        history = sess.get("conversation_history", [])
        assert len(history) == 2, "Conversation history should have two entries"
        assert history[1]["query"] == "What resources does McKinley provide?", "Second conversation history query mismatch"
        assert history[1]["response"] == "Response", "Second conversation history response mismatch"

def test_invalid_method(client):
    """Test that a GET request to /query returns a 405 Method Not Allowed."""
    response = client.get("/query")
    assert response.status_code == 405

if __name__ == "__main__":
    pytest.main()
