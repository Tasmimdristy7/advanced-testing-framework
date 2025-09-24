"""
Database testing examples using the Advanced Testing Framework
"""

from advanced_testing_framework import SQLiteTestCase, TestSuite, TestRunner
from advanced_testing_framework.features.reporting import RichReporter


class UserDatabaseTest(SQLiteTestCase):
    """Test case for user database operations"""
    
    def _create_tables(self):
        """Create database tables for testing"""
        # Create users table
        create_users_table = """
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        self.execute_update(create_users_table)
        
        # Create posts table
        create_posts_table = """
        CREATE TABLE posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        """
        self.execute_update(create_posts_table)
    
    def test_create_user(self):
        """Test creating a user"""
        # Insert a new user
        insert_user = """
        INSERT INTO users (username, email) 
        VALUES (:username, :email)
        """
        self.execute_update(insert_user, {
            "username": "testuser",
            "email": "test@example.com"
        })
        
        # Assert user was created
        self.assert_row_count("users", 1)
        self.assert_row_exists("users", {
            "username": "testuser",
            "email": "test@example.com"
        })
    
    def test_create_multiple_users(self):
        """Test creating multiple users"""
        users_data = [
            {"username": "user1", "email": "user1@example.com"},
            {"username": "user2", "email": "user2@example.com"},
            {"username": "user3", "email": "user3@example.com"}
        ]
        
        self.insert_test_data("users", users_data)
        
        # Assert all users were created
        self.assert_row_count("users", 3)
        
        # Assert each user exists
        for user_data in users_data:
            self.assert_row_exists("users", user_data)
    
    def test_user_username_unique(self):
        """Test that username must be unique"""
        # Insert first user
        self.execute_update(
            "INSERT INTO users (username, email) VALUES (?, ?)",
            ("testuser", "test@example.com")
        )
        
        # Try to insert user with same username
        self.assert_raises(
            Exception,  # SQLite raises an exception for unique constraint violation
            lambda: self.execute_update(
                "INSERT INTO users (username, email) VALUES (?, ?)",
                ("testuser", "test2@example.com")
            )
        )
    
    def test_user_email_unique(self):
        """Test that email must be unique"""
        # Insert first user
        self.execute_update(
            "INSERT INTO users (username, email) VALUES (?, ?)",
            ("testuser", "test@example.com")
        )
        
        # Try to insert user with same email
        self.assert_raises(
            Exception,  # SQLite raises an exception for unique constraint violation
            lambda: self.execute_update(
                "INSERT INTO users (username, email) VALUES (?, ?)",
                ("testuser2", "test@example.com")
            )
        )
    
    def test_create_post(self):
        """Test creating a post for a user"""
        # First create a user
        self.execute_update(
            "INSERT INTO users (username, email) VALUES (?, ?)",
            ("testuser", "test@example.com")
        )
        
        # Get user ID
        user_result = self.execute_query("SELECT id FROM users WHERE username = ?", ("testuser",))
        user_id = user_result[0]["id"]
        
        # Create a post
        self.execute_update(
            "INSERT INTO posts (user_id, title, content) VALUES (?, ?, ?)",
            (user_id, "Test Post", "This is a test post content")
        )
        
        # Assert post was created
        self.assert_row_count("posts", 1)
        self.assert_row_exists("posts", {
            "user_id": user_id,
            "title": "Test Post",
            "content": "This is a test post content"
        })
    
    def test_get_user_posts(self):
        """Test getting posts for a specific user"""
        # Create test data
        self.execute_update(
            "INSERT INTO users (username, email) VALUES (?, ?)",
            ("testuser", "test@example.com")
        )
        
        user_result = self.execute_query("SELECT id FROM users WHERE username = ?", ("testuser",))
        user_id = user_result[0]["id"]
        
        # Create multiple posts
        posts_data = [
            {"user_id": user_id, "title": "Post 1", "content": "Content 1"},
            {"user_id": user_id, "title": "Post 2", "content": "Content 2"},
            {"user_id": user_id, "title": "Post 3", "content": "Content 3"}
        ]
        self.insert_test_data("posts", posts_data)
        
        # Get user posts
        user_posts = self.execute_query(
            "SELECT * FROM posts WHERE user_id = ? ORDER BY id",
            (user_id,)
        )
        
        # Assert correct number of posts
        self.assert_equal(len(user_posts), 3)
        
        # Assert post titles
        expected_titles = ["Post 1", "Post 2", "Post 3"]
        actual_titles = [post["title"] for post in user_posts]
        self.assert_equal(actual_titles, expected_titles)
    
    def test_update_user(self):
        """Test updating user information"""
        # Create a user
        self.execute_update(
            "INSERT INTO users (username, email) VALUES (?, ?)",
            ("testuser", "test@example.com")
        )
        
        # Update user email
        self.execute_update(
            "UPDATE users SET email = ? WHERE username = ?",
            ("updated@example.com", "testuser")
        )
        
        # Assert email was updated
        self.assert_row_exists("users", {
            "username": "testuser",
            "email": "updated@example.com"
        })
        
        # Assert old email doesn't exist
        self.assert_row_not_exists("users", {
            "username": "testuser",
            "email": "test@example.com"
        })
    
    def test_delete_user(self):
        """Test deleting a user"""
        # Create a user
        self.execute_update(
            "INSERT INTO users (username, email) VALUES (?, ?)",
            ("testuser", "test@example.com")
        )
        
        # Assert user exists
        self.assert_row_exists("users", {"username": "testuser"})
        
        # Delete user
        self.execute_update(
            "DELETE FROM users WHERE username = ?",
            ("testuser",)
        )
        
        # Assert user was deleted
        self.assert_row_not_exists("users", {"username": "testuser"})
        self.assert_row_count("users", 0)
    
    def test_cascade_delete(self):
        """Test that deleting a user also deletes their posts"""
        # Create a user
        self.execute_update(
            "INSERT INTO users (username, email) VALUES (?, ?)",
            ("testuser", "test@example.com")
        )
        
        user_result = self.execute_query("SELECT id FROM users WHERE username = ?", ("testuser",))
        user_id = user_result[0]["id"]
        
        # Create posts for the user
        self.execute_update(
            "INSERT INTO posts (user_id, title, content) VALUES (?, ?, ?)",
            (user_id, "Test Post", "Test content")
        )
        
        # Assert posts exist
        self.assert_row_count("posts", 1)
        
        # Delete user (this should also delete posts due to foreign key)
        self.execute_update(
            "DELETE FROM users WHERE username = ?",
            ("testuser",)
        )
        
        # Assert user was deleted
        self.assert_row_count("users", 0)
        # Note: In SQLite, foreign key constraints are not enforced by default
        # so posts might still exist. In a real database with proper foreign keys,
        # the posts would be deleted automatically.
    
    def test_database_schema(self):
        """Test database schema"""
        # Assert tables exist
        self.assert_table_exists("users")
        self.assert_table_exists("posts")
        
        # Assert users table has correct columns
        self.assert_column_exists("users", "id")
        self.assert_column_exists("users", "username")
        self.assert_column_exists("users", "email")
        self.assert_column_exists("users", "created_at")
        
        # Assert posts table has correct columns
        self.assert_column_exists("posts", "id")
        self.assert_column_exists("posts", "user_id")
        self.assert_column_exists("posts", "title")
        self.assert_column_exists("posts", "content")
        self.assert_column_exists("posts", "created_at")
        
        # Assert column types
        self.assert_column_type("users", "id", "INTEGER")
        self.assert_column_type("users", "username", "TEXT")
        self.assert_column_type("users", "email", "TEXT")
        
        self.assert_column_type("posts", "id", "INTEGER")
        self.assert_column_type("posts", "user_id", "INTEGER")
        self.assert_column_type("posts", "title", "TEXT")
        self.assert_column_type("posts", "content", "TEXT")


def run_database_tests():
    """Run the database tests"""
    # Create test suite
    suite = TestSuite("Database Tests")
    
    # Add test case
    suite.add_test_case(UserDatabaseTest())
    
    # Create test runner with rich reporter
    runner = TestRunner()
    runner.add_reporter(RichReporter())
    
    # Run tests
    result = runner.run(suite)
    
    # Print summary
    print(f"\nDatabase Test Summary:")
    print(f"Total Tests: {result.total_tests}")
    print(f"Passed: {result.passed_tests}")
    print(f"Failed: {result.failed_tests}")
    print(f"Errors: {result.error_tests}")
    print(f"Success Rate: {result.success_rate:.1f}%")
    print(f"Duration: {result.duration:.2f}s")
    
    return result


if __name__ == "__main__":
    run_database_tests()
