"""
Database models and operations.
Currently using SQLite with simple queries. Can be migrated to SQLAlchemy for V3.
"""

import sqlite3
import logging
from datetime import datetime
from typing import List, Dict, Optional
from contextlib import contextmanager

from backend.config import get_config

logger = logging.getLogger(__name__)
config = get_config()


class Database:
    """Simple database wrapper for query history"""
    
    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or config.DATABASE_PATH
        self._init_db()
    
    def _init_db(self):
        """Create tables if they don't exist"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS queries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    query TEXT NOT NULL,
                    response TEXT NOT NULL,
                    sources TEXT,
                    llm_available BOOLEAN DEFAULT 1,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
            logger.info("Database initialized")
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Access columns by name
        try:
            yield conn
        finally:
            conn.close()
    
    def save_query(
        self,
        query: str,
        response: str,
        sources: Optional[List[Dict]] = None,
        llm_available: bool = True
    ) -> int:
        """
        Save a query and response to the database.
        
        Args:
            query: User's question
            response: System response
            sources: List of source documents
            llm_available: Whether LLM was available
            
        Returns:
            ID of inserted record
        """
        import json
        
        sources_json = json.dumps(sources) if sources else None
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO queries (query, response, sources, llm_available)
                VALUES (?, ?, ?, ?)
                """,
                (query, response, sources_json, llm_available)
            )
            conn.commit()
            record_id = cursor.lastrowid
            
            logger.info(f"Saved query with ID: {record_id}")
            return record_id
    
    def get_query(self, query_id: int) -> Optional[Dict]:
        """
        Retrieve a query by ID.
        
        Args:
            query_id: Database ID of query
            
        Returns:
            Dictionary with query data or None
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM queries WHERE id = ?",
                (query_id,)
            )
            row = cursor.fetchone()
            
            if row:
                return dict(row)
            return None
    
    def get_recent_queries(self, limit: int = 10) -> List[Dict]:
        """
        Get recent queries.
        
        Args:
            limit: Number of queries to return
            
        Returns:
            List of query dictionaries
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT id, query, response, timestamp
                FROM queries
                ORDER BY timestamp DESC
                LIMIT ?
                """,
                (limit,)
            )
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    
    def get_query_history(
        self,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict]:
        """
        Get paginated query history.
        
        Args:
            limit: Number of queries to return
            offset: Number of queries to skip
            
        Returns:
            List of query dictionaries
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT *
                FROM queries
                ORDER BY timestamp DESC
                LIMIT ? OFFSET ?
                """,
                (limit, offset)
            )
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    
    def get_stats(self) -> Dict:
        """
        Get database statistics.
        
        Returns:
            Dictionary with stats
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Total queries
            cursor.execute("SELECT COUNT(*) as total FROM queries")
            total = cursor.fetchone()['total']
            
            # Queries today
            cursor.execute("""
                SELECT COUNT(*) as today
                FROM queries
                WHERE DATE(timestamp) = DATE('now')
            """)
            today = cursor.fetchone()['today']
            
            # LLM availability
            cursor.execute("""
                SELECT
                    SUM(CASE WHEN llm_available = 1 THEN 1 ELSE 0 END) as with_llm,
                    SUM(CASE WHEN llm_available = 0 THEN 1 ELSE 0 END) as without_llm
                FROM queries
            """)
            llm_stats = cursor.fetchone()
            
            return {
                "total_queries": total,
                "queries_today": today,
                "queries_with_llm": llm_stats['with_llm'] or 0,
                "queries_without_llm": llm_stats['without_llm'] or 0
            }


# Global instance
_database = None


def get_database() -> Database:
    """Get or create the global database instance"""
    global _database
    if _database is None:
        _database = Database()
    return _database

