"""
API Routes for the Flask application.
Handles HTTP endpoints for querying, history, and stats.
"""

import logging
from flask import Blueprint, request, jsonify, session

from backend.services.rag_service import get_rag_service
from backend.models.database import get_database

logger = logging.getLogger(__name__)

# Create blueprint
api = Blueprint('api', __name__)

# Get service instances
rag_service = get_rag_service()
database = get_database()


@api.route('/query', methods=['POST'])
def handle_query():
    """
    Handle user queries through the RAG pipeline.
    
    Expected form data:
        - query: User's question
        
    Returns:
        JSON response with answer and sources
    """
    try:
        # Get query from request
        data = request.form
        query = data.get('query', '').strip()
        
        if not query:
            return jsonify({
                "error": "No query provided"
            }), 400
        
        logger.info(f"Received query: {query}")
        
        # Get or initialize conversation history
        conversation_history = session.get("conversation_history", [])
        
        # Process query through RAG pipeline
        result = rag_service.process_query(query, conversation_history=conversation_history)
        
        # Log retrieved sources for debugging
        logger.info(f"📝 Query: {query}")
        logger.info(f"🔍 Retrieved {len(result.get('sources', []))} sources:")
        for idx, source in enumerate(result.get('sources', []), 1):
            logger.info(f"  {idx}. {source['title']}")
            logger.info(f"     {source['url']}")
        
        # Update conversation history
        conversation_history.append({
            "query": query,
            "response": result["model_response"]
        })
        session["conversation_history"] = conversation_history[-10:]  # Keep last 10
        
        # Save to database
        database.save_query(
            query=query,
            response=result["model_response"],
            sources=result.get("sources", []),
            llm_available=result.get("llm_available", True)
        )
        
        # Format response for frontend
        formatted_response = rag_service.format_response(result)
        
        return jsonify(formatted_response)
        
    except Exception as e:
        logger.error(f"Error handling query: {e}", exc_info=True)
        return jsonify({
            "error": "An error occurred processing your query",
            "details": str(e)
        }), 500


@api.route('/history', methods=['GET'])
def get_history():
    """
    Get query history.
    
    Query parameters:
        - limit: Number of results (default: 10)
        - offset: Pagination offset (default: 0)
        
    Returns:
        JSON array of historical queries
    """
    try:
        limit = request.args.get('limit', 10, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        history = database.get_query_history(limit=limit, offset=offset)
        
        return jsonify({
            "history": history,
            "count": len(history)
        })
        
    except Exception as e:
        logger.error(f"Error fetching history: {e}", exc_info=True)
        return jsonify({
            "error": "An error occurred fetching history"
        }), 500


@api.route('/history/<int:query_id>', methods=['GET'])
def get_query_detail(query_id: int):
    """
    Get details for a specific query.
    
    Args:
        query_id: Database ID of query
        
    Returns:
        JSON with query details
    """
    try:
        query = database.get_query(query_id)
        
        if not query:
            return jsonify({
                "error": "Query not found"
            }), 404
        
        return jsonify(query)
        
    except Exception as e:
        logger.error(f"Error fetching query {query_id}: {e}", exc_info=True)
        return jsonify({
            "error": "An error occurred fetching query details"
        }), 500


@api.route('/stats', methods=['GET'])
def get_stats():
    """
    Get database statistics.
    
    Returns:
        JSON with usage statistics
    """
    try:
        stats = database.get_stats()
        return jsonify(stats)
        
    except Exception as e:
        logger.error(f"Error fetching stats: {e}", exc_info=True)
        return jsonify({
            "error": "An error occurred fetching statistics"
        }), 500


@api.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint.
    
    Returns:
        JSON with service status
    """
    try:
        # Check if services are initialized
        vector_store_ok = rag_service.vector_store._initialized
        llm_available = rag_service.llm_service.is_available()
        
        return jsonify({
            "status": "healthy",
            "services": {
                "vector_store": "ok" if vector_store_ok else "not_initialized",
                "llm": "available" if llm_available else "fallback_mode",
                "database": "ok"
            }
        })
        
    except Exception as e:
        logger.error(f"Health check failed: {e}", exc_info=True)
        return jsonify({
            "status": "unhealthy",
            "error": str(e)
        }), 500


@api.route('/clear-history', methods=['POST'])
def clear_session_history():
    """
    Clear conversation history for current session.
    
    Returns:
        JSON confirmation
    """
    try:
        session["conversation_history"] = []
        return jsonify({
            "message": "Conversation history cleared"
        })
        
    except Exception as e:
        logger.error(f"Error clearing history: {e}", exc_info=True)
        return jsonify({
            "error": "An error occurred clearing history"
        }), 500

