import pickle
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import json
import os
from typing import List, Dict, Tuple, Optional

# load embedding model locally
model = SentenceTransformer('all-MiniLM-L6-v2')

# making these vars global so that this file can be functionalized
index = None
metadata = None
scraped_data = None

# Get default paths relative to this file's location
_default_dir = os.path.dirname(os.path.abspath(__file__))
_default_index = os.path.join(_default_dir, "faiss_index.pkl")
_default_data = os.path.join(_default_dir, "scraped_data_clean.json")

def init_faiss(faiss_index_path=None, scraped_data_path=None):
    """
    Initializes FAISS index and metadata and loads the scraped data.

    Parameters:
        faiss_index_path | Str | Path to McKinley FAISS index (default: uses file's directory)
        scraped_data_path | Str | Path to json file with scraped data (default: uses file's directory)

    Returns:
        Bool: True if the initialization was successful
    """
    global index, metadata, scraped_data

    # Use default paths if not provided
    if faiss_index_path is None:
        faiss_index_path = _default_index
    if scraped_data_path is None:
        scraped_data_path = _default_data

    # Load the FAISS index
    with open(faiss_index_path, "rb") as f:
        data = pickle.load(f)

    index = data["index"]
    metadata = data["metadata"]

    # Load the scraped data to look up full text after match found with FAISS
    with open(scraped_data_path, "r", encoding="utf-8") as f:
        scraped_data = json.load(f)

    return True


#vectorize query, search with FAISS, return top 3 results
def search(query, k=3):
    """
    Vectorizes the query, searches the FAISS index, and returns the top k 
    (default is 3) results.

    Parameters:
        query | Str | Query from the user
        k | Int = 3 | Number of top results to return

    Returns:
        Tuple() --- TODO: need to come back and finish this docstring once i 
        figure out what the type is lol
    """
    query_embedding = model.encode([query])
    query_embedding = np.array(query_embedding).astype("float32")
    distances, indices = index.search(query_embedding, k)
    return distances, indices


# test_queries = [
#     "I need help with a prescription refill",
#     "Where can I get my medications renewed?",
#     "What mental health services are available?",
#     "I want to talk to someone about my anxiety",
#     "Do you offer immunizations and allergy tests?",
#     "How do I get vaccinated for travel?",
#     "What are the clinic hours for the lab?",
#     "Can I schedule a gynecological exam?",
#     "I'm looking for help with medication counseling",
#     "I need to get my lab work done",
# ]

def get_context_for_query(query, k=5) -> List[Dict]:
    """
    Get full context for a query including metadata and text. This will be 
    passed in to the LLM. 

    Parameters:
        query | Str | Query from the user
        k | Int = 5 | Number of top results to return
    
    Returns:
        contexts | List[Dict] | A list of context dictionaries for each top 
        result returned, where each dictionary consists of the rank of the 
        result, the url associated with it, the title, the similarity distance
        from the vectorized query, and the full text associated with that
        result.
    """

    global metadata, scraped_data

    if metadata is None or scraped_data is None:
        init_faiss()

    distances, indices = search(query, k)
    contexts = []
    
    for rank, idx in enumerate(indices[0], start=1):
        meta = metadata[idx]
        url = meta["url"]
        title = meta["title"]
        distance = distances[0][rank - 1]


        # keeping these in case we want to add a verbose flag in the future
        # print(f"Rank {rank}:")
        # print(f"URL: {url}")
        # print(f"Title: {title}")
        # print(f"Distance: {distances[0][rank-1]:.4f}")

        # Look up the full text from the cleaned JSON file for the top result only
        # if rank == 1: # ↓
        full_text = scraped_data.get(url, {}).get("text", "[No text available]")
        
        # same as above w/ verbose flag
        # print("\nFull Text of Top Result:")
        # print(full_text[:1000])
        # print("\n" + "-" * 50)

        # construct context dict and add to list
        contexts.append({
            "rank": rank,
            "url": url,
            "title": title,
            "distance": float(distance),
            "text": full_text
        })

    return contexts


# # pipe these results into the LLM
# for query in test_queries:
#     distances, indices = search(query, k=3)
#     print("Query:", query)



        

#     print("-" * 100, "\n")
