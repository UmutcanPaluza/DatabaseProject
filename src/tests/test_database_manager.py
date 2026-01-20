"""
Unit tests for Database Manager
"""

import unittest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core.database_manager import DatabaseManager, SQLiteAdapter


class TestDatabaseManager(unittest.TestCase):
    """Test cases for DatabaseManager"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.db_manager = DatabaseManager()
    
    def test_get_adapter(self):
        """Test getting database adapters"""
        self.assertIsNotNone(self.db_manager.get_adapter("sqlite"))
        self.assertIsNotNone(self.db_manager.get_adapter("postgresql"))
        self.assertIsNotNone(self.db_manager.get_adapter("mysql"))
        self.assertIsNotNone(self.db_manager.get_adapter("redis"))
        self.assertIsNone(self.db_manager.get_adapter("invalid"))
    
    def test_sqlite_connection(self):
        """Test SQLite connection"""
        adapter = self.db_manager.get_adapter("sqlite")
        self.assertIsNotNone(adapter)
        
        success, error = self.db_manager.test_connection("sqlite", path=":memory:")
        self.assertTrue(success)
    
    def test_save_connection(self):
        """Test saving connection"""
        config = {"path": ":memory:"}
        result = self.db_manager.save_connection("test_sqlite", "sqlite", config)
        self.assertTrue(result)
        
        conn = self.db_manager.get_connection("test_sqlite")
        self.assertIsNotNone(conn)
        self.assertEqual(conn["type"], "sqlite")
    
    def test_list_connections(self):
        """Test listing connections"""
        self.db_manager.save_connection("test1", "sqlite", {"path": ":memory:"})
        self.db_manager.save_connection("test2", "sqlite", {"path": ":memory:"})
        
        connections = self.db_manager.list_connections()
        self.assertIn("test1", connections)
        self.assertIn("test2", connections)


class TestSQLiteAdapter(unittest.TestCase):
    """Test cases for SQLiteAdapter"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.adapter = SQLiteAdapter()
    
    def test_connect(self):
        """Test SQLite connection"""
        result = self.adapter.connect(":memory:")
        self.assertTrue(result)
    
    def test_list_tables(self):
        """Test listing tables"""
        self.adapter.connect(":memory:")
        # Create a test table
        cursor = self.adapter.connection.cursor()
        cursor.execute("CREATE TABLE test (id INTEGER PRIMARY KEY, name TEXT)")
        self.adapter.connection.commit()
        
        tables = self.adapter.list_tables()
        self.assertIn("test", tables)
    
    def test_execute_query(self):
        """Test executing queries"""
        self.adapter.connect(":memory:")
        cursor = self.adapter.connection.cursor()
        cursor.execute("CREATE TABLE test (id INTEGER PRIMARY KEY, name TEXT)")
        cursor.execute("INSERT INTO test (name) VALUES ('test')")
        self.adapter.connection.commit()
        
        results, error = self.adapter.execute_query("SELECT * FROM test")
        self.assertIsNone(error)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["name"], "test")


if __name__ == '__main__':
    unittest.main()
