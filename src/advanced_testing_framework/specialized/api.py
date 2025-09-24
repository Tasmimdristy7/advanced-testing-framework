"""
API testing capabilities
"""

import json
from typing import Any, Dict, List, Optional, Union
from urllib.parse import urljoin

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    # Create dummy classes for when requests is not available
    class Session:
        pass
    class Response:
        pass

from ..core.test_case import TestCase


class APITestCase(TestCase):
    """
    Base class for API testing with HTTP client capabilities
    """
    
    def __init__(self):
        super().__init__()
        self.base_url = None
        self.session = requests.Session()
        self.headers = {}
        self.auth = None
        self.timeout = 30
        self.last_response = None
    
    def set_base_url(self, base_url: str) -> None:
        """Set the base URL for API requests"""
        self.base_url = base_url.rstrip('/')
    
    def set_headers(self, headers: Dict[str, str]) -> None:
        """Set default headers for all requests"""
        self.headers.update(headers)
        self.session.headers.update(headers)
    
    def set_auth(self, auth: Union[tuple, requests.auth.AuthBase]) -> None:
        """Set authentication for requests"""
        self.auth = auth
        self.session.auth = auth
    
    def set_timeout(self, timeout: float) -> None:
        """Set timeout for requests"""
        self.timeout = timeout
    
    def _make_url(self, endpoint: str) -> str:
        """Construct full URL from endpoint"""
        if self.base_url is None:
            raise ValueError("Base URL not set. Call set_base_url() first.")
        
        endpoint = endpoint.lstrip('/')
        return urljoin(self.base_url + '/', endpoint)
    
    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None, **kwargs) -> requests.Response:
        """Make a GET request"""
        url = self._make_url(endpoint)
        kwargs.setdefault('timeout', self.timeout)
        kwargs.setdefault('auth', self.auth)
        
        self.last_response = self.session.get(url, params=params, **kwargs)
        return self.last_response
    
    def post(self, endpoint: str, data: Optional[Union[Dict, str]] = None, json_data: Optional[Dict] = None, **kwargs) -> requests.Response:
        """Make a POST request"""
        url = self._make_url(endpoint)
        kwargs.setdefault('timeout', self.timeout)
        kwargs.setdefault('auth', self.auth)
        
        if json_data is not None:
            kwargs['json'] = json_data
        elif data is not None:
            kwargs['data'] = data
        
        self.last_response = self.session.post(url, **kwargs)
        return self.last_response
    
    def put(self, endpoint: str, data: Optional[Union[Dict, str]] = None, json_data: Optional[Dict] = None, **kwargs) -> requests.Response:
        """Make a PUT request"""
        url = self._make_url(endpoint)
        kwargs.setdefault('timeout', self.timeout)
        kwargs.setdefault('auth', self.auth)
        
        if json_data is not None:
            kwargs['json'] = json_data
        elif data is not None:
            kwargs['data'] = data
        
        self.last_response = self.session.put(url, **kwargs)
        return self.last_response
    
    def patch(self, endpoint: str, data: Optional[Union[Dict, str]] = None, json_data: Optional[Dict] = None, **kwargs) -> requests.Response:
        """Make a PATCH request"""
        url = self._make_url(endpoint)
        kwargs.setdefault('timeout', self.timeout)
        kwargs.setdefault('auth', self.auth)
        
        if json_data is not None:
            kwargs['json'] = json_data
        elif data is not None:
            kwargs['data'] = data
        
        self.last_response = self.session.patch(url, **kwargs)
        return self.last_response
    
    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        """Make a DELETE request"""
        url = self._make_url(endpoint)
        kwargs.setdefault('timeout', self.timeout)
        kwargs.setdefault('auth', self.auth)
        
        self.last_response = self.session.delete(url, **kwargs)
        return self.last_response
    
    # Response assertion methods
    def assert_status_code(self, expected_code: int, message: Optional[str] = None) -> None:
        """Assert that the last response has the expected status code"""
        if self.last_response is None:
            raise AssertionError("No response available. Make a request first.")
        
        actual_code = self.last_response.status_code
        if actual_code != expected_code:
            msg = message or f"Expected status code {expected_code}, but got {actual_code}"
            raise AssertionError(msg)
    
    def assert_status_success(self, message: Optional[str] = None) -> None:
        """Assert that the last response has a success status code (2xx)"""
        if self.last_response is None:
            raise AssertionError("No response available. Make a request first.")
        
        if not (200 <= self.last_response.status_code < 300):
            msg = message or f"Expected success status code (2xx), but got {self.last_response.status_code}"
            raise AssertionError(msg)
    
    def assert_status_client_error(self, message: Optional[str] = None) -> None:
        """Assert that the last response has a client error status code (4xx)"""
        if self.last_response is None:
            raise AssertionError("No response available. Make a request first.")
        
        if not (400 <= self.last_response.status_code < 500):
            msg = message or f"Expected client error status code (4xx), but got {self.last_response.status_code}"
            raise AssertionError(msg)
    
    def assert_status_server_error(self, message: Optional[str] = None) -> None:
        """Assert that the last response has a server error status code (5xx)"""
        if self.last_response is None:
            raise AssertionError("No response available. Make a request first.")
        
        if not (500 <= self.last_response.status_code < 600):
            msg = message or f"Expected server error status code (5xx), but got {self.last_response.status_code}"
            raise AssertionError(msg)
    
    def assert_response_time(self, max_seconds: float, message: Optional[str] = None) -> None:
        """Assert that the last response was received within the specified time"""
        if self.last_response is None:
            raise AssertionError("No response available. Make a request first.")
        
        response_time = self.last_response.elapsed.total_seconds()
        if response_time > max_seconds:
            msg = message or f"Expected response time <= {max_seconds}s, but got {response_time:.3f}s"
            raise AssertionError(msg)
    
    def assert_content_type(self, expected_type: str, message: Optional[str] = None) -> None:
        """Assert that the last response has the expected content type"""
        if self.last_response is None:
            raise AssertionError("No response available. Make a request first.")
        
        actual_type = self.last_response.headers.get('content-type', '')
        if expected_type not in actual_type:
            msg = message or f"Expected content type '{expected_type}', but got '{actual_type}'"
            raise AssertionError(msg)
    
    def assert_header_exists(self, header_name: str, message: Optional[str] = None) -> None:
        """Assert that the last response has the specified header"""
        if self.last_response is None:
            raise AssertionError("No response available. Make a request first.")
        
        if header_name not in self.last_response.headers:
            msg = message or f"Expected header '{header_name}' not found in response"
            raise AssertionError(msg)
    
    def assert_header_value(self, header_name: str, expected_value: str, message: Optional[str] = None) -> None:
        """Assert that the last response has the specified header with expected value"""
        if self.last_response is None:
            raise AssertionError("No response available. Make a request first.")
        
        actual_value = self.last_response.headers.get(header_name)
        if actual_value != expected_value:
            msg = message or f"Expected header '{header_name}' to be '{expected_value}', but got '{actual_value}'"
            raise AssertionError(msg)
    
    def assert_json_response(self, message: Optional[str] = None) -> Dict[str, Any]:
        """Assert that the last response contains valid JSON and return parsed data"""
        if self.last_response is None:
            raise AssertionError("No response available. Make a request first.")
        
        try:
            return self.last_response.json()
        except json.JSONDecodeError as e:
            msg = message or f"Expected JSON response, but got invalid JSON: {e}"
            raise AssertionError(msg)
    
    def assert_json_field_exists(self, field_name: str, message: Optional[str] = None) -> Any:
        """Assert that the JSON response contains the specified field"""
        json_data = self.assert_json_response()
        
        if field_name not in json_data:
            msg = message or f"Expected JSON field '{field_name}' not found in response"
            raise AssertionError(msg)
        
        return json_data[field_name]
    
    def assert_json_field_value(self, field_name: str, expected_value: Any, message: Optional[str] = None) -> None:
        """Assert that the JSON response field has the expected value"""
        actual_value = self.assert_json_field_exists(field_name)
        
        if actual_value != expected_value:
            msg = message or f"Expected JSON field '{field_name}' to be '{expected_value}', but got '{actual_value}'"
            raise AssertionError(msg)
    
    def assert_json_schema(self, schema: Dict[str, Any], message: Optional[str] = None) -> None:
        """Assert that the JSON response matches the specified schema"""
        try:
            import jsonschema
            json_data = self.assert_json_response()
            jsonschema.validate(json_data, schema)
        except ImportError:
            raise AssertionError("jsonschema library not available. Install with: pip install jsonschema")
        except jsonschema.ValidationError as e:
            msg = message or f"JSON response does not match schema: {e.message}"
            raise AssertionError(msg)
    
    def assert_response_contains(self, text: str, message: Optional[str] = None) -> None:
        """Assert that the response text contains the specified string"""
        if self.last_response is None:
            raise AssertionError("No response available. Make a request first.")
        
        if text not in self.last_response.text:
            msg = message or f"Expected response to contain '{text}', but it was not found"
            raise AssertionError(msg)
    
    def assert_response_not_contains(self, text: str, message: Optional[str] = None) -> None:
        """Assert that the response text does not contain the specified string"""
        if self.last_response is None:
            raise AssertionError("No response available. Make a request first.")
        
        if text in self.last_response.text:
            msg = message or f"Expected response to not contain '{text}', but it was found"
            raise AssertionError(msg)
    
    def assert_cookies_exist(self, message: Optional[str] = None) -> None:
        """Assert that the response contains cookies"""
        if self.last_response is None:
            raise AssertionError("No response available. Make a request first.")
        
        if not self.last_response.cookies:
            msg = message or "Expected response to contain cookies, but none were found"
            raise AssertionError(msg)
    
    def assert_cookie_exists(self, cookie_name: str, message: Optional[str] = None) -> None:
        """Assert that the response contains the specified cookie"""
        if self.last_response is None:
            raise AssertionError("No response available. Make a request first.")
        
        if cookie_name not in self.last_response.cookies:
            msg = message or f"Expected cookie '{cookie_name}' not found in response"
            raise AssertionError(msg)
    
    def assert_cookie_value(self, cookie_name: str, expected_value: str, message: Optional[str] = None) -> None:
        """Assert that the response cookie has the expected value"""
        if self.last_response is None:
            raise AssertionError("No response available. Make a request first.")
        
        actual_value = self.last_response.cookies.get(cookie_name)
        if actual_value != expected_value:
            msg = message or f"Expected cookie '{cookie_name}' to be '{expected_value}', but got '{actual_value}'"
            raise AssertionError(msg)
