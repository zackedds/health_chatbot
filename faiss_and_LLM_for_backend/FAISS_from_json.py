import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import pickle

with open("scraped_data.json", "r", encoding="utf-8") as f:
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

# Save FAISS index and metadata to pickle
with open("faiss_index.pkl", "wb") as f:
    pickle.dump({"index": index, "metadata": metadata}, f)

print("FAISS index and metadata saved to faiss_index.pkl")