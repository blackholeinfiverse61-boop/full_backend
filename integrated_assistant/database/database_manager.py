"""
Database Manager for Integrated Assistant
Complete version with all required tables including embeddings
"""

import sqlite3
import logging
from typing import List, Tuple, Optional, Any

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Simple database manager for SQLite operations."""
    
    def __init__(self, db_path: str = "assistant_demo.db"):
        self.db_path = db_path
        self.initialized = False
    
    def table_exists(self, cursor, table_name):
        """Check if a table exists in the database."""
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
        return cursor.fetchone() is not None
    
    def initialize(self):
        """Initialize the database with all required tables."""
        if self.initialized:
            logger.info("Database already initialized")
            return
            
        try:
            logger.info(f"Initializing database at {self.db_path}")
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create messages table if it doesn't exist
            if not self.table_exists(cursor, 'messages'):
                cursor.execute('''
                    CREATE TABLE messages (
                        message_id TEXT PRIMARY KEY,
                        user_id TEXT NOT NULL,
                        platform TEXT NOT NULL,
                        message_text TEXT NOT NULL,
                        timestamp TEXT NOT NULL
                    )
                ''')
                logger.info("Created messages table")
            else:
                logger.info("Messages table already exists")
            
            # Create summaries table if it doesn't exist
            if not self.table_exists(cursor, 'summaries'):
                cursor.execute('''
                    CREATE TABLE summaries (
                        summary_id TEXT PRIMARY KEY,
                        message_id TEXT,
                        user_id TEXT NOT NULL,
                        summary_text TEXT NOT NULL,
                        timestamp TEXT NOT NULL,
                        FOREIGN KEY (message_id) REFERENCES messages (message_id)
                    )
                ''')
                logger.info("Created summaries table")
            else:
                logger.info("Summaries table already exists")
            
            # Create tasks table if it doesn't exist
            if not self.table_exists(cursor, 'tasks'):
                cursor.execute('''
                    CREATE TABLE tasks (
                        task_id TEXT PRIMARY KEY,
                        summary_id TEXT,
                        user_id TEXT NOT NULL,
                        task_text TEXT NOT NULL,
                        priority TEXT,
                        timestamp TEXT NOT NULL,
                        FOREIGN KEY (summary_id) REFERENCES summaries (summary_id)
                    )
                ''')
                logger.info("Created tasks table")
            else:
                logger.info("Tasks table already exists")
            
            # Create feedback table if it doesn't exist
            if not self.table_exists(cursor, 'feedback'):
                cursor.execute('''
                    CREATE TABLE feedback (
                        feedback_id TEXT PRIMARY KEY,
                        summary_id TEXT,
                        task_id TEXT,
                        rating TEXT NOT NULL,
                        comment TEXT,
                        timestamp TEXT NOT NULL,
                        FOREIGN KEY (summary_id) REFERENCES summaries (summary_id),
                        FOREIGN KEY (task_id) REFERENCES tasks (task_id)
                    )
                ''')
                logger.info("Created feedback table")
            else:
                logger.info("Feedback table already exists")
            
            # Create embeddings table exactly as it was in the past database manager
            if not self.table_exists(cursor, 'embeddings'):
                cursor.execute('''
                    CREATE TABLE embeddings (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        item_type TEXT NOT NULL,
                        item_id TEXT NOT NULL,
                        vector_blob TEXT NOT NULL,
                        timestamp TEXT NOT NULL,
                        text_content TEXT,
                        UNIQUE(item_type, item_id)
                    )
                ''')
                logger.info("Created embeddings table")
            else:
                logger.info("Embeddings table already exists")
            
            # Create responses table if it doesn't exist
            if not self.table_exists(cursor, 'responses'):
                cursor.execute('''
                    CREATE TABLE responses (
                        response_id TEXT PRIMARY KEY,
                        task_id TEXT,
                        user_id TEXT,
                        response_text TEXT,
                        tone TEXT,
                        status TEXT,
                        timestamp TEXT,
                        FOREIGN KEY (task_id) REFERENCES tasks (task_id)
                    )
                ''')
                logger.info("Created responses table")
            else:
                logger.info("Responses table already exists")
            
            # Create coach_feedback table if it doesn't exist
            if not self.table_exists(cursor, 'coach_feedback'):
                cursor.execute('''
                    CREATE TABLE coach_feedback (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        summary_id TEXT,
                        task_id TEXT,
                        response_id TEXT,
                        score INTEGER,
                        comment TEXT,
                        timestamp TEXT,
                        FOREIGN KEY (summary_id) REFERENCES summaries (summary_id),
                        FOREIGN KEY (task_id) REFERENCES tasks (task_id),
                        FOREIGN KEY (response_id) REFERENCES responses (response_id)
                    )
                ''')
                logger.info("Created coach_feedback table")
            else:
                logger.info("Coach_feedback table already exists")
            
            # Create metrics table if it doesn't exist
            if not self.table_exists(cursor, 'metrics'):
                cursor.execute('''
                    CREATE TABLE metrics (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        endpoint TEXT NOT NULL,
                        status_code INTEGER,
                        latency_ms REAL,
                        timestamp TEXT
                    )
                ''')
                logger.info("Created metrics table")
            else:
                logger.info("Metrics table already exists")
            
            conn.commit()
            conn.close()
            self.initialized = True
            logger.info(f"Database initialized successfully at {self.db_path}")
            
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            raise
    
    def execute_query_all(self, query: str, params: Optional[dict] = None) -> List[Tuple]:
        """Execute a SELECT query and return all results."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
                
            results = cursor.fetchall()
            conn.close()
            return results
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            raise
    
    def execute_update(self, query: str, params: Optional[dict] = None) -> int:
        """Execute an INSERT/UPDATE/DELETE query and return number of affected rows."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
                
            conn.commit()
            row_count = cursor.rowcount
            conn.close()
            return row_count
        except Exception as e:
            logger.error(f"Error executing update: {e}")
            raise

# Global database manager instance
db_manager = DatabaseManager()