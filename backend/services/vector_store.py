"""
Vector Store Service - FAISS-based semantic search
Handles embedding generation, index loading, and similarity search.
"""

import pickle
import logging
from pathlib import Path
from typing import List, Dict, Optional

import numpy as np
import faiss
from sentence_transformers import SentenceTransformer, CrossEncoder

from backend.config import get_config

logger = logging.getLogger(__name__)
config = get_config()


class VectorStore:
    """
    Manages FAISS vector index for semantic search.
    Handles loading, searching, and re-ranking of documents.
    """
    
    def __init__(
        self,
        index_path: Optional[Path] = None,
        data_path: Optional[Path] = None,
        embedding_model: Optional[str] = None
    ):
        """
        Initialize the vector store.
        
        Args:
            index_path: Path to FAISS index pickle file
            data_path: Path to scraped data JSON file
            embedding_model: Name of sentence transformer model
        """
        self.index_path = index_path or config.FAISS_INDEX_PATH
        self.data_path = data_path or config.SCRAPED_DATA_PATH
        self.embedding_model_name = embedding_model or config.EMBEDDING_MODEL
        
        # Initialize models
        logger.info(f"Loading embedding model: {self.embedding_model_name}")
        self.embedding_model = SentenceTransformer(self.embedding_model_name)
        self.cross_encoder = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
        
        # Lazy load index and data
        self.index = None
        self.metadata = None
        self.scraped_data = None
        self._initialized = False
    
    def initialize(self) -> bool:
        """
        Load FAISS index and metadata.
        
        Returns:
            True if initialization successful
        
        Raises:
            FileNotFoundError: If index or data files don't exist
        """
        if self._initialized:
            logger.info("Vector store already initialized")
            return True
        
        try:
            # Load FAISS index
            logger.info(f"Loading FAISS index from: {self.index_path}")
            with open(self.index_path, "rb") as f:
                data = pickle.load(f)
            
            self.index = data["index"]
            self.metadata = data["metadata"]
            logger.info(f"Loaded index with {self.index.ntotal} vectors")
            
            # Load scraped data
            logger.info(f"Loading scraped data from: {self.data_path}")
            import json
            with open(self.data_path, "r", encoding="utf-8") as f:
                self.scraped_data = json.load(f)
            
            logger.info(f"Loaded {len(self.scraped_data)} documents")
            self._initialized = True
            return True
            
        except FileNotFoundError as e:
            logger.error(f"Failed to load vector store files: {e}")
            raise
        except Exception as e:
            logger.error(f"Error initializing vector store: {e}")
            raise
    
    def search(self, query: str, k: int = 5) -> tuple:
        """
        Search for similar documents using FAISS.
        
        Args:
            query: Search query text
            k: Number of results to return
            
        Returns:
            Tuple of (distances, indices)
        """
        if not self._initialized:
            self.initialize()
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query])
        query_embedding = np.array(query_embedding).astype("float32")
        
        # Search index
        distances, indices = self.index.search(query_embedding, k)
        
        return distances, indices
    
    def get_context_for_query(self, query: str, k: int = 5) -> List[Dict]:
        """
        Get full context for a query including metadata and text.
        
        Args:
            query: Search query text
            k: Number of results to return
            
        Returns:
            List of context dictionaries with metadata
        """
        if not self._initialized:
            self.initialize()
        
        distances, indices = self.search(query, k)
        contexts = []
        
        for rank, idx in enumerate(indices[0], start=1):
            meta = self.metadata[idx]
            url = meta["url"]
            title = meta["title"]
            distance = distances[0][rank - 1]
            
            # Look up full text from scraped data
            full_text = self.scraped_data.get(url, {}).get("text", "[No text available]")
            
            contexts.append({
                "rank": rank,
                "url": url,
                "title": title,
                "distance": float(distance),
                "text": full_text
            })
        
        return contexts
    
    def rerank_contexts(self, query: str, contexts: List[Dict], top_k: int = 3) -> List[Dict]:
        """
        Re-rank retrieved contexts using a cross-encoder for better relevance.
        
        Args:
            query: Original search query
            contexts: List of context dictionaries
            top_k: Number of top results to return after re-ranking
            
        Returns:
            Re-ranked list of top_k contexts
        """
        # Calculate relevance scores
        scores = self.cross_encoder.predict([(query, ctx['text']) for ctx in contexts])
        
        # Add scores to contexts
        for idx, ctx in enumerate(contexts):
            ctx['rerank_score'] = float(scores[idx])
        
        # Sort by score and return top k
        sorted_contexts = sorted(contexts, key=lambda x: x['rerank_score'], reverse=True)
        return sorted_contexts[:top_k]


# Global instance (singleton pattern)
_vector_store = None


def get_vector_store() -> VectorStore:
    """
    Get or create the global vector store instance.
    
    Returns:
        VectorStore instance
    """
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store

