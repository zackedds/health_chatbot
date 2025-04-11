# team-14-project
# McKinley Health Center Chatbot — Backend AI

This backend AI is part of a project aimed at simplifying access to student health services at the University of Illinois Urbana-Champaign. It powers an AI-driven chatbot that helps students navigate the McKinley Health Center website by answering natural language questions and returning relevant resources.

## Overview

The backend performs the following main tasks:
- Scrapes and cleans web pages from the McKinley Health Center website.
- Converts the text into semantic embeddings using `sentence-transformers`.
- Stores and searches the embeddings efficiently using `FAISS`.
- Interfaces with an LLM (e.g., GPT) to generate helpful, context-aware responses based on retrieved documents.

## Technologies Used

- **Flask** — Lightweight web framework for serving the API.
- **FAISS** — Fast Approximate Nearest Neighbor search for vector similarity.
- **SentenceTransformers** — Converts user queries and website text into vector embeddings.
- **BeautifulSoup** — Scrapes and parses HTML content.
- **NumPy** — Handles numerical array data used for FAISS.
- **Pickle** — Stores and loads the FAISS index.

## Key Files

- `scrape_json.py` — Scrapes and saves cleaned website text to JSON.
- `FAISS_from_json.py` — Converts scraped text to embeddings and builds the FAISS index, saves to .pkl file.
- `load_FAISS_pkl.py` — Loads the FAISS index and metadata for querying from `FAISS_from_json.py`.
- `FAISS_LLM_interface_prompted.py` — Accepts user queries, retrieves matching content using FAISS, and returns it to the frontend.

## How It Works

1. **Scraping**: The McKinley Health Center website is crawled and cleaned. The output is stored in a JSON file.
2. **Embedding & Indexing**: All cleaned text is converted into vectors and indexed with FAISS. The index and associated metadata are saved as `.pkl` files.
3. **Querying**: A user query is vectorized, compared against the FAISS index, and the top N matching documents are returned.
4. **LLM Integration**: The top 'N documents, along with the user query, are sent to an LLM to generate response directing users towards useful resources.

## Rebuilding Vectorized Backend

1. Create and activate a conda environment:
   ```bash
   conda create -n healthbot python=3.11
   conda activate healthbot
   ```
   Or create and activate a venv environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Scrape the website:
   ```bash
   python scrape_json.py
   ```

4. Build the FAISS index:
   ```bash
   python FAISS_from_json.py
   ```

## Example Query

Run backend:
```bash
python faiss_and_LLM_for_backend/FAISS_LLM_interface_prompted.py
```

Then test it with:
```bash
"I have a cold, what should I do?"
```

# McKinley Health Center Chatbot — Backend Server

## Overview

The backend server performs the following main tasks:
- Provides a Flask API to connect the backend AI and React frontend.
- Has a `/query` path that accepts a `PUT` request with the user query.
- Interfaces the LLM for a response based of the user query.
- Stores previous user queries in a SQLite database to allow user to see history.
- Stores previous user queries in FAISS database to provide additional context to the LLM.

## Technologies Used

- **Flask** — Lightweight web framework for serving the API.
- **SQLite3** — Lightweight local database stored in a .db file.

## Key Files

- `app.py` — Main server Flask file with API routes.
- `queries_responses.py` — SQLite3 database that stores history of queries and responses.
- `test_app.py` - Test suite using pyTest framework.

## Running Backend Server
1. Create and activate a conda environment:
   ```bash
   conda create -n healthbot python=3.11
   conda activate healthbot
   ```
   Or create and activate a venv environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the API server:
   ```bash
   python app.py
   ```

## Running Backend Server Tests
1. Create and activate a conda environment:
   ```bash
   conda create -n healthbot python=3.11
   conda activate healthbot
   ```
   Or create and activate a venv environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the test suite:
   ```bash
   cd tests
   pytest test_app.py
   ```

# McKinley Health Center Chatbot — React Frontend

## Running Frontend
1. Create and activate a conda environment:
   ```bash
   conda create -n healthbot python=3.11
   conda activate healthbot
   ```
   Or create and activate a venv environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the React server:
   ```bash
   cd frontend
   npm start
   ```

## Coming Soon

- User query history
- LLM response caching


## What the Hook Does

- Runs pytest before each commit
- Aborts the commit if any test fails
- Provides instructions for bypassing the hook if needed

---

## Setup Instructions

In terminal, run:

```bash
code .git/hooks/pre-commit
```

Paste in this code:

```bash
#!/bin/bash
echo "🔍 Running tests before commit..."

pytest tests/
if [ $? -ne 0 ]; then
  echo "Tests failed! Commit aborted."
  echo "To commit anyways, use: git commit --no-verify -m \"your commit message\""
  exit 1
else
  echo "Tests passed. Proceeding with commit..."
fi
```

Then make it executable:

```bash
chmod +x .git/hooks/pre-commit
```