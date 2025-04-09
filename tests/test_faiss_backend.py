import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from faiss_and_LLM_for_backend.FAISS_LLM_interface import rerank_contexts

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

############# Cross-encoder Unit Tests ################
class MockCrossEncoder:
    def __init__(self, model_name: str):
        pass

    def predict(self, pairs):
        # just a mock encoder, so we want this to be deterministic
        # just let anything with "counseling" be high scored as a placeholder
        return [1.0 if "counseling" in text.lower() else 0.0 for _, text in pairs]

def mock_cross_encoder_constructor(model_name: str):
    return MockCrossEncoder(model_name=model_name)

def test_rerank_with_mock_model(monkeypatch):
    """Tests that rerank_contexts correctly reranks based on the given Cross Encoder."""
    # use monkeypatch to get backend to use mock cross encoder
    monkeypatch.setattr("faiss_and_LLM_for_backend.FAISS_LLM_interface.CrossEncoder", mock_cross_encoder_constructor)

    # define test contexts to simulate diff documents 
    contexts = [
        {"title": "General Info", "text": "Our facility provides various general services."},
        {"title": "Mental Health", "text": "We provide expert counseling and therapy sessions for mental health."},
        {"title": "Pharmacy", "text": "Pharmacy services including prescription refills are available."},
    ]
    query = "I need counseling for my anxiety"
    ranked = rerank_contexts(query, contexts, top_k=2)
    assert len(ranked) == 2, "Expected exactly 2 documents to be returned."
    assert ranked[0]["title"] == "Mental Health", "Expected 'Mental Health' to be ranked highest."

def test_rerank_top_k(monkeypatch):
    """Tests that rerank_contexts correctly returns the correct number of contexts."""
    # use monkeypatch to get backend to use mock cross encoder
    monkeypatch.setattr("faiss_and_LLM_for_backend.FAISS_LLM_interface.CrossEncoder", mock_cross_encoder_constructor)
    
    # define test contexts to simulate diff documents 
    contexts = [
        {"title": "General Info", "text": "General facility information."},
        {"title": "Mental Health", "text": "Counseling and therapy sessions are provided here."},
        {"title": "Pharmacy", "text": "Pharmacy services for prescriptions."},
        {"title": "Nutrition", "text": "Nutritional guidance and diet planning."},
    ]
    query = "I need counseling advice"
    ranked = rerank_contexts(query, contexts, top_k=3)
    assert len(ranked) == 3, "Expected top_k number of contexts returned."
    
def test_rerank_no_matches(monkeypatch):
    """Tests that even if scores are not high, rerank_contexts still returns the top_k results."""
    # use monkeypatch to get backend to use mock cross encoder
    monkeypatch.setattr("faiss_and_LLM_for_backend.FAISS_LLM_interface.CrossEncoder", mock_cross_encoder_constructor)
    
    # define test contexts to simulate diff documents 
    contexts = [
        {"title": "General Info", "text": "Basic facility information."},
        {"title": "Pharmacy", "text": "Pharmacy services with focus on prescriptions."},
    ]
    query = "I need nutritional guidance"
    ranked = rerank_contexts(query, contexts, top_k=2)
    assert len(ranked) == 2, "Expected two contexts returned even if none match highly."

    