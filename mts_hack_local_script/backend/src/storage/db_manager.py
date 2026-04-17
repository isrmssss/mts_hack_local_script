import sqlite3
from typing import List, Tuple, Any, Optional
from contextlib import contextmanager
import logging

logger = logging.getLogger(__name__)


class DbManager:
    """SQLite connection pool"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.connection = None
    
    def get_connection(self) -> sqlite3.Connection:
        if not self.connection:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
        return self.connection
    
    def execute(self, query: str, params: Tuple = ()) -> sqlite3.Cursor:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        return cursor
    
    def query(self, query: str, params: Tuple = ()) -> List[sqlite3.Row]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()
    
    @contextmanager
    def transaction(self):
        conn = self.get_connection()
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Transaction error: {e}")
            raise
    
    def close(self):
        if self.connection:
            self.connection.close()
            self.connection = None