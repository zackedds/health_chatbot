import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

def create_test_index():

    model = SentenceTransformer('all-MiniLM-L6-v2')
    
    # sample inputs
    docs = [
        "Medical Services: Immunizations and checkups",
        "Pharmacy: Prescription refills and medication counseling",
        "Mental Health: Counseling and therapy sessions"
    ]
    # embeddings
    embeddings = model.encode(docs)
    embeddings = np.array(embeddings).astype('float32')
    
    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(embeddings)
    
    # Create simple metadata for each document to match each
    metadata = [
        {"doc_id": 0, "title": "Medical Services"},
        {"doc_id": 1, "title": "Pharmacy"},
        {"doc_id": 2, "title": "Mental Health"},
    ]
    
    return index, metadata, model

def test_index_size():
    """
    Check that the FAISS index contains the same number of vectors as metadata.
    """

    index, metadata, _ = create_test_index()
    assert index.ntotal == len(metadata), "Index size does not match metadata length"

def test_pharmacy_query():
    """
    Test that a pharmacy-related query returns the Pharmacy document.
    """

    index, metadata, model = create_test_index()
    query = "I need help refilling my prescription"
    query_emb = model.encode([query]).astype('float32')
    distances, indices = index.search(query_emb, k=1)
    top_idx = indices[0][0]
    top_title = metadata[top_idx]["title"]
    assert "Pharmacy" in top_title, "Pharmacy query did not return Pharmacy document"

def test_mental_health_query():
    """
    Test that a mental health-related query returns the Mental Health document.
    """
    
    index, metadata, model = create_test_index()
    query = "I'm feeling anxious and need someone to talk to"
    query_emb = model.encode([query]).astype('float32')
    distances, indices = index.search(query_emb, k=1)
    top_idx = indices[0][0]
    top_title = metadata[top_idx]["title"]
    assert "Mental Health" in top_title, "Mental health query did not return Mental Health document"