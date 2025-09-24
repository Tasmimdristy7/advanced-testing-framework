"""
Database testing capabilities
"""

import sqlite3
from typing import Any, Dict, List, Optional, Union

try:
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker
    SQLALCHEMY_AVAILABLE = True
except ImportError:
    SQLALCHEMY_AVAILABLE = False
    # Create dummy classes for when SQLAlchemy is not available
    class create_engine:
        pass
    class text:
        pass
    class sessionmaker:
        pass

from ..core.test_case import TestCase


class DatabaseTestCase(TestCase):
    """
    Base class for database testing with setup and teardown capabilities
    """
    
    def __init__(self):
        super().__init__()
        self.engine = None
        self.session = None
        self.connection = None
        self.database_url = None
        self._setup_database()
    
    def _setup_database(self) -> None:
        """Setup database connection - override in subclasses"""
        # Default to in-memory SQLite for testing
        self.database_url = "sqlite:///:memory:"
        self.engine = create_engine(self.database_url)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
        self.connection = self.engine.connect()
    
    def setUp(self) -> None:
        """Setup database before each test"""
        super().setUp()
        # Recreate connection for each test
        self._setup_database()
        # Create tables if they don't exist
        self._create_tables()
    
    def tearDown(self) -> None:
        """Cleanup database after each test"""
        # Rollback any uncommitted changes
        if self.session:
            self.session.rollback()
        # Close connections
        if self.connection:
            self.connection.close()
        if self.session:
            self.session.close()
        # Call parent tearDown
        super().tearDown()
    
    def _create_tables(self) -> None:
        """Create database tables - override in subclasses"""
        pass
    
    def execute_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Execute a SQL query and return results
        
        Args:
            query: SQL query string
            params: Optional parameters for the query
            
        Returns:
            List of dictionaries representing query results
        """
        if params is None:
            params = {}
        
        result = self.connection.execute(text(query), params)
        columns = result.keys()
        rows = result.fetchall()
        
        return [dict(zip(columns, row)) for row in rows]
    
    def execute_update(self, query: str, params: Optional[Union[Dict[str, Any], tuple, list]] = None) -> int:
        """
        Execute an update/insert/delete query
        
        Args:
            query: SQL query string
            params: Optional parameters for the query (dict, tuple, or list)
            
        Returns:
            Number of affected rows
        """
        if params is None:
            result = self.connection.execute(text(query))
        else:
            result = self.connection.execute(text(query), params)
        return result.rowcount
    
    def assert_table_exists(self, table_name: str, message: Optional[str] = None) -> None:
        """Assert that a table exists in the database"""
        query = """
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name=:table_name
        """
        result = self.execute_query(query, {"table_name": table_name})
        
        if not result:
            msg = message or f"Table '{table_name}' does not exist"
            raise AssertionError(msg)
    
    def assert_table_not_exists(self, table_name: str, message: Optional[str] = None) -> None:
        """Assert that a table does not exist in the database"""
        query = """
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name=:table_name
        """
        result = self.execute_query(query, {"table_name": table_name})
        
        if result:
            msg = message or f"Table '{table_name}' should not exist"
            raise AssertionError(msg)
    
    def assert_row_count(self, table_name: str, expected_count: int, message: Optional[str] = None) -> None:
        """Assert that a table has the expected number of rows"""
        query = f"SELECT COUNT(*) as count FROM {table_name}"
        result = self.execute_query(query)
        actual_count = result[0]['count'] if result else 0
        
        if actual_count != expected_count:
            msg = message or f"Expected {expected_count} rows in '{table_name}', but got {actual_count}"
            raise AssertionError(msg)
    
    def assert_row_exists(self, table_name: str, conditions: Dict[str, Any], message: Optional[str] = None) -> None:
        """Assert that a row exists with the given conditions"""
        where_clause = " AND ".join([f"{key} = :{key}" for key in conditions.keys()])
        query = f"SELECT COUNT(*) as count FROM {table_name} WHERE {where_clause}"
        result = self.execute_query(query, conditions)
        count = result[0]['count'] if result else 0
        
        if count == 0:
            msg = message or f"No row found in '{table_name}' with conditions {conditions}"
            raise AssertionError(msg)
    
    def assert_row_not_exists(self, table_name: str, conditions: Dict[str, Any], message: Optional[str] = None) -> None:
        """Assert that no row exists with the given conditions"""
        where_clause = " AND ".join([f"{key} = :{key}" for key in conditions.keys()])
        query = f"SELECT COUNT(*) as count FROM {table_name} WHERE {where_clause}"
        result = self.execute_query(query, conditions)
        count = result[0]['count'] if result else 0
        
        if count > 0:
            msg = message or f"Row found in '{table_name}' with conditions {conditions}, but should not exist"
            raise AssertionError(msg)
    
    def assert_column_exists(self, table_name: str, column_name: str, message: Optional[str] = None) -> None:
        """Assert that a column exists in a table"""
        query = f"PRAGMA table_info({table_name})"
        result = self.execute_query(query)
        columns = [row['name'] for row in result]
        
        if column_name not in columns:
            msg = message or f"Column '{column_name}' does not exist in table '{table_name}'"
            raise AssertionError(msg)
    
    def assert_column_type(self, table_name: str, column_name: str, expected_type: str, message: Optional[str] = None) -> None:
        """Assert that a column has the expected type"""
        query = f"PRAGMA table_info({table_name})"
        result = self.execute_query(query)
        
        for row in result:
            if row['name'] == column_name:
                actual_type = row['type'].upper()
                expected_type_upper = expected_type.upper()
                
                if actual_type != expected_type_upper:
                    msg = message or f"Column '{column_name}' in table '{table_name}' has type '{actual_type}', expected '{expected_type}'"
                    raise AssertionError(msg)
                return
        
        msg = message or f"Column '{column_name}' not found in table '{table_name}'"
        raise AssertionError(msg)
    
    def insert_test_data(self, table_name: str, data: List[Dict[str, Any]]) -> None:
        """Insert test data into a table"""
        if not data:
            return
        
        columns = list(data[0].keys())
        placeholders = [f":{col}" for col in columns]
        
        query = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({', '.join(placeholders)})"
        
        for row in data:
            self.execute_update(query, row)
    
    def clear_table(self, table_name: str) -> None:
        """Clear all data from a table"""
        query = f"DELETE FROM {table_name}"
        self.execute_update(query)
    
    def get_table_data(self, table_name: str, conditions: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Get all data from a table with optional conditions"""
        query = f"SELECT * FROM {table_name}"
        params = {}
        
        if conditions:
            where_clause = " AND ".join([f"{key} = :{key}" for key in conditions.keys()])
            query += f" WHERE {where_clause}"
            params = conditions
        
        return self.execute_query(query, params)


class SQLiteTestCase(DatabaseTestCase):
    """
    Specialized test case for SQLite databases
    """
    
    def __init__(self, database_path: Optional[str] = None):
        self.database_path = database_path or ":memory:"
        super().__init__()
    
    def _setup_database(self) -> None:
        """Setup SQLite database connection"""
        if self.database_path == ":memory:":
            self.database_url = "sqlite:///:memory:"
        else:
            self.database_url = f"sqlite:///{self.database_path}"
        
        self.engine = create_engine(self.database_url)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
        self.connection = self.engine.connect()


class PostgreSQLTestCase(DatabaseTestCase):
    """
    Specialized test case for PostgreSQL databases
    """
    
    def __init__(self, 
                 host: str = "localhost",
                 port: int = 5432,
                 database: str = "test_db",
                 username: str = "test_user",
                 password: str = "test_pass"):
        self.host = host
        self.port = port
        self.database = database
        self.username = username
        self.password = password
        super().__init__()
    
    def _setup_database(self) -> None:
        """Setup PostgreSQL database connection"""
        self.database_url = f"postgresql://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"
        self.engine = create_engine(self.database_url)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
        self.connection = self.engine.connect()
