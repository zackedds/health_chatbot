# team-14-project
# McKinley Health Center Chatbot — Backend

This backend is part of a project aimed at simplifying access to student health services at the University of Illinois Urbana-Champaign. It powers an AI-driven chatbot that helps students navigate the McKinley Health Center website by answering natural language questions and returning relevant resources.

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

- `scraper.py` — Scrapes and saves cleaned website text to JSON.
- `vectorize.py` — Converts scraped text to embeddings and builds the FAISS index.
- `query.py` — Accepts user queries, retrieves matching content using FAISS, and returns it to the frontend.
- `load_FAISS_pkl.py` — Loads the FAISS index and metadata for querying.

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

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Scrape the website:
   ```bash
   python scraper.py
   ```

4. Build the FAISS index:
   ```bash
   python vectorize.py
   ```

## Running Backend
1. Create and activate a conda environment:
   ```bash
   conda create -n healthbot python=3.11
   conda activate healthbot
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the API server:
   ```bash
   python query.py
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

## Coming Soon

- User query history
- LLM response caching