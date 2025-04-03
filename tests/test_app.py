import os
import sqlite3
import pytest
from flask import json

# Ensure Python can find the app module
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
            init_db()  # Ensure the test database is initialized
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
    """Test the /query endpoint with a mock response."""
    test_query = "What is AI?"

    # Mock the function that processes the query
    def mock_process_query_and_format_result(query):
        return f"Mock response for: {query}"

    monkeypatch.setattr("app.process_query_and_format_result", mock_process_query_and_format_result)

    response = client.post("/query", data={"query": test_query})
    assert response.status_code == 200

    response_json = response.get_json()
    assert response_json == "Mock response for: What is AI?", "Response does not match expected output"

    # Check if the query was stored in the database
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("SELECT query, response FROM queries ORDER BY id DESC LIMIT 1")
    db_query, db_response = c.fetchone()
    conn.close()

    assert db_query == test_query, "Query was not stored in the database"
    assert db_response == "Mock response for: What is AI?", "Response was not stored correctly"

def test_query_post_empty(client, monkeypatch):
    """Test sending an empty query while mocking FAISS processing."""
    
    # Mock FAISS processing function to prevent file not found errors
    def mock_process_query_and_format_result(query):
        return "Mock response"

    monkeypatch.setattr("app.process_query_and_format_result", mock_process_query_and_format_result)

    response = client.post("/query", data={"query": ""})
    assert response.status_code == 200
    assert response.get_json() == "Mock response"

def test_cors_headers(client):
    """Test if CORS headers are present."""
    response = client.options("/query")  # Send an OPTIONS request
    assert "Access-Control-Allow-Origin" in response.headers

if __name__ == "__main__":
    pytest.main()
