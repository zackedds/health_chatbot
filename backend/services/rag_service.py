"""
RAG Service - Retrieval Augmented Generation Pipeline
Orchestrates vector search, re-ranking, prompt generation, and LLM querying.
"""

import logging
from typing import List, Dict, Optional

from backend.config import get_config
from backend.services.vector_store import get_vector_store
from backend.services.llm_service import get_llm_service

logger = logging.getLogger(__name__)
config = get_config()


class RAGService:
    """
    Manages the full RAG pipeline:
    1. Retrieve relevant documents from vector store
    2. Re-rank results for relevance
    3. Generate contextual prompt
    4. Query LLM for response
    """
    
    def __init__(self):
        self.vector_store = get_vector_store()
        self.llm_service = get_llm_service()
        
        # Ensure vector store is initialized
        if not self.vector_store._initialized:
            self.vector_store.initialize()
    
    def generate_rag_prompt(
        self,
        query: str,
        contexts: List[Dict],
        conversation_history: Optional[List[Dict]] = None
    ) -> str:
        """
        Generate a RAG prompt combining query, contexts, and conversation history.
        
        Args:
            query: User's question
            contexts: Retrieved context documents
            conversation_history: Previous conversation turns
            
        Returns:
            Formatted prompt for LLM
        """
        prompt = (
            "You are a friendly and knowledgeable assistant for the University of Illinois Urbana-Champaign (UIUC). "
            "Based on the following information from UIUC resources, please provide a conversational and comprehensive answer to the query. "
            "Synthesize the information into a coherent narrative and be helpful without adding unnecessary disclaimers.\n\n"
        )
        
        # Add conversation history if available
        if conversation_history:
            prompt += "Previous conversation:\n"
            for turn in conversation_history[-3:]:  # Last 3 turns to avoid token limit
                prompt += f"User: {turn['query']}\nAssistant: {turn['response']}\n"
            prompt += "\n"
        
        # Add retrieved contexts
        prompt += "Here is information that might help answer the query:\n\n"
        for ctx in contexts:
            prompt += f"--- Information from {ctx['title']} ---\n"
            # Limit context length to avoid token limits
            text_preview = ctx['text'][:800] if len(ctx['text']) > 800 else ctx['text']
            prompt += f"{text_preview}...\n\n"
        
        # Add the user's question
        prompt += f"User Query: {query}\n\n"
        prompt += "Assistant Response:"
        
        return prompt
    
    def process_query(
        self,
        query: str,
        conversation_history: Optional[List[Dict]] = None,
        top_k: Optional[int] = None,
        rerank_k: Optional[int] = None
    ) -> Dict:
        """
        Process a user query through the complete RAG pipeline.
        
        Args:
            query: User's question
            conversation_history: Previous conversation turns
            top_k: Number of initial documents to retrieve
            rerank_k: Number of documents after re-ranking
            
        Returns:
            Dictionary containing:
                - query: Original query
                - model_response: LLM generated response
                - sources: List of source documents
                - contexts: Full context information
        """
        top_k = top_k or config.TOP_K_RETRIEVAL
        rerank_k = rerank_k or config.TOP_K_RERANK
        
        logger.info(f"Processing query: {query}")
        
        try:
            # Step 1: Retrieve candidate documents from vector store
            logger.info(f"Retrieving top {top_k} documents")
            contexts = self.vector_store.get_context_for_query(query, k=top_k)
            
            # Step 2: Re-rank for relevance
            logger.info(f"Re-ranking to top {rerank_k}")
            contexts = self.vector_store.rerank_contexts(query, contexts, top_k=rerank_k)
            
            # Step 3: Generate RAG prompt
            rag_prompt = self.generate_rag_prompt(query, contexts, conversation_history)
            
            # Step 4: Query LLM
            logger.info("Querying LLM")
            llm_response = self.llm_service.generate(rag_prompt)
            
            # Step 5: Format response
            sources = [
                {
                    "title": ctx["title"],
                    "url": ctx["url"],
                    "relevance_score": ctx.get("rerank_score", 0.0)
                }
                for ctx in contexts
            ]
            
            result = {
                "query": query,
                "model_response": llm_response.strip(),
                "sources": sources,
                "contexts": contexts,  # Full context for debugging
                "llm_available": self.llm_service.is_available()
            }
            
            logger.info("Query processed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error processing query: {e}", exc_info=True)
            return {
                "query": query,
                "model_response": f"Sorry, an error occurred while processing your query: {str(e)}",
                "sources": [],
                "contexts": [],
                "llm_available": False,
                "error": str(e)
            }
    
    def format_response(self, result: Dict) -> str:
        """
        Format RAG result as a human-readable string.
        
        Args:
            result: Dictionary from process_query()
            
        Returns:
            Formatted string response
        """
        output = []
        output.append(f"\n🔎 Query: {result['query']}")
        output.append(f"\n🤖 Response:\n{result['model_response']}")
        
        if result.get('sources'):
            output.append("\n\n🔗 Sources:")
            for i, source in enumerate(result['sources'], 1):
                output.append(f"  {i}. {source['title']}")
                output.append(f"     {source['url']}")
                if 'relevance_score' in source:
                    output.append(f"     (Relevance: {source['relevance_score']:.3f})")
        
        return "\n".join(output)


# Global instance
_rag_service = None


def get_rag_service() -> RAGService:
    """Get or create the global RAG service instance"""
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService()
    return _rag_service

