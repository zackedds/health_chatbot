import pickle
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import json

# Load the FAISS
with open("faiss_index.pkl", "rb") as f:
    data = pickle.load(f)

index = data["index"]
metadata = data["metadata"]

model = SentenceTransformer('all-MiniLM-L6-v2')

#vectorize query, search with FAISS, return top 3 results
def search(query, k=3):
    query_embedding = model.encode([query])
    query_embedding = np.array(query_embedding).astype("float32")
    distances, indices = index.search(query_embedding, k)
    return distances, indices


test_queries = [
    "I need help with a prescription refill",
    "Where can I get my medications renewed?",
    "What mental health services are available?",
    "I want to talk to someone about my anxiety",
    "Do you offer immunizations and allergy tests?",
    "How do I get vaccinated for travel?",
    "What are the clinic hours for the lab?",
    "Can I schedule a gynecological exam?",
    "I'm looking for help with medication counseling",
    "I need to get my lab work done",
]

# Load the scraped data to look up full text after match found with FAISS
with open("scraped_data_clean.json", "r", encoding="utf-8") as f:
    scraped_data = json.load(f)


# pipe these results into the LLM
for query in test_queries:
    distances, indices = search(query, k=3)
    print("Query:", query)

    for rank, idx in enumerate(indices[0], start=1):
        meta = metadata[idx]
        url = meta["url"]
        title = meta["title"]

        print(f"Rank {rank}:")
        print(f"URL: {url}")
        print(f"Title: {title}")
        print(f"Distance: {distances[0][rank-1]:.4f}")

        # Look up the full text from the cleaned JSON file for the top result only
        # if rank == 1: # ↓
        full_text = scraped_data.get(url, {}).get("text", "[No text available]")
        print("\nFull Text of Top Result:")
        print(full_text[:1000])
        print("\n" + "-" * 50)

        

    print("-" * 100, "\n")