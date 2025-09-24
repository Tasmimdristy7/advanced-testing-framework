"""
API testing examples using the Advanced Testing Framework
"""

import json
from advanced_testing_framework import APITestCase, TestSuite, TestRunner
from advanced_testing_framework.features.reporting import RichReporter


class JSONPlaceholderAPITest(APITestCase):
    """Test case for JSONPlaceholder API"""
    
    def setUp(self):
        """Setup API test case"""
        super().setUp()
        self.set_base_url("https://jsonplaceholder.typicode.com")
        self.set_headers({
            "Content-Type": "application/json",
            "User-Agent": "Advanced-Testing-Framework/1.0"
        })
    
    def test_get_posts(self):
        """Test GET /posts endpoint"""
        response = self.get("/posts")
        
        # Assert response status
        self.assert_status_success()
        self.assert_status_code(200)
        
        # Assert response time
        self.assert_response_time(5.0)  # Should respond within 5 seconds
        
        # Assert content type
        self.assert_content_type("application/json")
        
        # Assert JSON response
        data = self.assert_json_response()
        self.assert_true(isinstance(data, list))
        self.assert_greater(len(data), 0)
        
        # Assert first post structure
        first_post = data[0]
        self.assert_in("id", first_post)
        self.assert_in("title", first_post)
        self.assert_in("body", first_post)
        self.assert_in("userId", first_post)
    
    def test_get_single_post(self):
        """Test GET /posts/1 endpoint"""
        response = self.get("/posts/1")
        
        self.assert_status_success()
        self.assert_json_response()
        
        data = response.json()
        self.assert_equal(data["id"], 1)
        self.assert_true("title" in data)
        self.assert_true("body" in data)
    
    def test_get_nonexistent_post(self):
        """Test GET /posts/999999 (should return 404)"""
        response = self.get("/posts/999999")
        
        # This endpoint might return 404 or 200 with empty data
        # depending on the API implementation
        self.assert_true(response.status_code in [200, 404])
    
    def test_create_post(self):
        """Test POST /posts endpoint"""
        new_post = {
            "title": "Test Post",
            "body": "This is a test post",
            "userId": 1
        }
        
        response = self.post("/posts", json_data=new_post)
        
        self.assert_status_success()
        self.assert_json_response()
        
        data = response.json()
        self.assert_equal(data["title"], "Test Post")
        self.assert_equal(data["body"], "This is a test post")
        self.assert_equal(data["userId"], 1)
        self.assert_in("id", data)  # API should assign an ID
    
    def test_update_post(self):
        """Test PUT /posts/1 endpoint"""
        updated_post = {
            "id": 1,
            "title": "Updated Post",
            "body": "This post has been updated",
            "userId": 1
        }
        
        response = self.put("/posts/1", json_data=updated_post)
        
        self.assert_status_success()
        self.assert_json_response()
        
        data = response.json()
        self.assert_equal(data["title"], "Updated Post")
        self.assert_equal(data["body"], "This post has been updated")
    
    def test_delete_post(self):
        """Test DELETE /posts/1 endpoint"""
        response = self.delete("/posts/1")
        
        # DELETE typically returns 200 or 204
        self.assert_true(response.status_code in [200, 204])
    
    def test_get_user_posts(self):
        """Test GET /posts?userId=1 endpoint"""
        response = self.get("/posts", params={"userId": 1})
        
        self.assert_status_success()
        self.assert_json_response()
        
        data = response.json()
        self.assert_true(isinstance(data, list))
        
        # All posts should belong to user 1
        for post in data:
            self.assert_equal(post["userId"], 1)


class HTTPBinAPITest(APITestCase):
    """Test case for HTTPBin API"""
    
    def setUp(self):
        """Setup API test case"""
        super().setUp()
        self.set_base_url("https://httpbin.org")
        self.set_headers({
            "User-Agent": "Advanced-Testing-Framework/1.0"
        })
    
    def test_get_request(self):
        """Test GET /get endpoint"""
        response = self.get("/get")
        
        self.assert_status_success()
        self.assert_json_response()
        
        data = response.json()
        self.assert_in("url", data)
        self.assert_in("headers", data)
        self.assert_in("args", data)
    
    def test_post_request(self):
        """Test POST /post endpoint"""
        test_data = {"message": "Hello, World!"}
        response = self.post("/post", json_data=test_data)
        
        self.assert_status_success()
        self.assert_json_response()
        
        data = response.json()
        self.assert_in("json", data)
        self.assert_equal(data["json"]["message"], "Hello, World!")
    
    def test_put_request(self):
        """Test PUT /put endpoint"""
        test_data = {"message": "Updated message"}
        response = self.put("/put", json_data=test_data)
        
        self.assert_status_success()
        self.assert_json_response()
        
        data = response.json()
        self.assert_in("json", data)
        self.assert_equal(data["json"]["message"], "Updated message")
    
    def test_delete_request(self):
        """Test DELETE /delete endpoint"""
        response = self.delete("/delete")
        
        self.assert_status_success()
        self.assert_json_response()
    
    def test_status_codes(self):
        """Test various status code endpoints"""
        # Test 200 OK
        response = self.get("/status/200")
        self.assert_status_code(200)
        
        # Test 404 Not Found
        response = self.get("/status/404")
        self.assert_status_code(404)
        
        # Test 500 Internal Server Error
        response = self.get("/status/500")
        self.assert_status_code(500)
    
    def test_response_headers(self):
        """Test response headers"""
        response = self.get("/headers")
        
        self.assert_status_success()
        self.assert_header_exists("content-type")
        self.assert_header_value("content-type", "application/json")
    
    def test_response_time(self):
        """Test response time"""
        response = self.get("/delay/1")  # 1 second delay
        
        self.assert_status_success()
        self.assert_response_time(2.0)  # Should complete within 2 seconds


def run_api_tests():
    """Run the API tests"""
    # Create test suite
    suite = TestSuite("API Tests")
    
    # Add test cases
    suite.add_test_case(JSONPlaceholderAPITest())
    suite.add_test_case(HTTPBinAPITest())
    
    # Create test runner with rich reporter
    runner = TestRunner()
    runner.add_reporter(RichReporter())
    
    # Run tests
    result = runner.run(suite)
    
    # Print summary
    print(f"\nAPI Test Summary:")
    print(f"Total Tests: {result.total_tests}")
    print(f"Passed: {result.passed_tests}")
    print(f"Failed: {result.failed_tests}")
    print(f"Errors: {result.error_tests}")
    print(f"Success Rate: {result.success_rate:.1f}%")
    print(f"Duration: {result.duration:.2f}s")
    
    return result


if __name__ == "__main__":
    run_api_tests()
