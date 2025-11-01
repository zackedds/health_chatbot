import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import pickle
import os

# Path to scraped data in the backend directory
script_dir = os.path.dirname(__file__)
data_dir = os.path.join(script_dir, "..", "backend", "data")
os.makedirs(data_dir, exist_ok=True)
input_file = os.path.join(data_dir, "scraped_data_clean.json")

print(f"Loading scraped data from: {input_file}")
with open(input_file, "r", encoding="utf-8") as f:
    data = json.load(f)

documents = []
metadata = []
for url, content in data.items():
    title = content.get("title", "No Title")
    text = content.get("text", "")
    combined_text = f"{title}\n{text}"
    documents.append(combined_text)
    metadata.append({"url": url, "title": title})

model = SentenceTransformer('all-MiniLM-L6-v2')
embeddings = model.encode(documents)
embeddings = np.array(embeddings).astype('float32')

dim = embeddings.shape[1]
index = faiss.IndexFlatL2(dim)
index.add(embeddings)
print(f"FAISS index built with {index.ntotal} documents.")

# Save FAISS index and metadata to pickle in the backend directory
output_file = os.path.join(data_dir, "faiss_index.pkl")
with open(output_file, "wb") as f:
    pickle.dump({"index": index, "metadata": metadata}, f)

print(f"FAISS index and metadata saved to {output_file}")