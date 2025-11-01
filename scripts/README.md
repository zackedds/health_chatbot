# Data Pipeline Scripts

This directory contains scripts for scraping data and building FAISS indexes.

## Scripts

### 1. `scrape_json.py`
Scrapes website content and saves it as clean JSON data.

**Usage:**
```bash
# From the project root
cd scripts
conda activate healthbot
python scrape_json.py
```

**Configuration:**
- Edit the `start_url` variable in the script (line 75) to change the website to scrape
- Adjust `max_depth` to control how deep the crawler goes (default: 0 for single page)

**Output:**
- Creates `../faiss_and_LLM_for_backend/scraped_data_clean.json`

### 2. `FAISS_from_json.py`
Builds a FAISS vector index from the scraped JSON data.

**Usage:**
```bash
# From the project root
cd scripts
conda activate healthbot
python FAISS_from_json.py
```

**What it does:**
1. Loads `scraped_data_clean.json`
2. Generates embeddings using `all-MiniLM-L6-v2` model
3. Builds FAISS index
4. Saves index and metadata to `faiss_index.pkl`

**Output:**
- Creates `../faiss_and_LLM_for_backend/faiss_index.pkl`

## Complete Pipeline

To rebuild the entire data pipeline:

```bash
cd scripts

# Step 1: Scrape data
python scrape_json.py

# Step 2: Build FAISS index
python FAISS_from_json.py
```

## Adding New Data Sources

For V2 expansion to multiple UIUC sources:

1. **Create source-specific scrapers** (e.g., `scrape_reddit.py`, `scrape_uiuc_web.py`)
2. **Organize data by source** in separate JSON files
3. **Build separate indexes** for each source
4. **Update the backend** to query multiple indexes

Example structure for V2:
```
faiss_and_LLM_for_backend/
├── data/
│   ├── mckinley/
│   │   ├── scraped_data.json
│   │   └── faiss_index.pkl
│   ├── reddit/
│   │   ├── scraped_data.json
│   │   └── faiss_index.pkl
│   └── uiuc_web/
│       ├── scraped_data.json
│       └── faiss_index.pkl
```

## Notes

- The scraper includes a 1-second delay between requests to be respectful to servers
- PDF files are automatically skipped
- Only internal links (same domain) are followed
- The FAISS index uses L2 distance for similarity search

