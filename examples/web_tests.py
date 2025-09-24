"""
Web testing examples using Playwright with the Advanced Testing Framework
"""

import asyncio
from advanced_testing_framework import WebTestCase, TestSuite, TestRunner
from advanced_testing_framework.features.reporting import RichReporter


class GoogleSearchTest(WebTestCase):
    """Test case for Google search functionality"""
    
    async def test_google_search(self):
        """Test basic Google search"""
        # Navigate to Google
        await self.navigate_to("https://www.google.com")
        
        # Assert we're on Google
        await self.assert_title_contains("Google")
        await self.assert_url_contains("google.com")
        
        # Search for something
        search_box = 'input[name="q"]'
        await self.fill(search_box, "Playwright testing")
        await self.press_key("Enter")
        
        # Wait for results
        await self.wait_for_load_state("networkidle")
        
        # Assert search results
        await self.assert_page_contains("Playwright")
        await self.assert_url_contains("search")
    
    async def test_google_images(self):
        """Test Google Images search"""
        await self.navigate_to("https://www.google.com")
        
        # Click on Images link
        await self.click('a[href*="tbm=isch"]')
        await self.wait_for_load_state("networkidle")
        
        # Assert we're on images page
        await self.assert_url_contains("tbm=isch")
    
    async def test_google_advanced_search(self):
        """Test Google advanced search"""
        await self.navigate_to("https://www.google.com/advanced_search")
        
        # Fill in search terms
        await self.fill('input[name="as_q"]', "Python testing")
        await self.fill('input[name="as_epq"]', "framework")
        
        # Submit search
        await self.click('input[type="submit"]')
        await self.wait_for_load_state("networkidle")
        
        # Assert results
        await self.assert_page_contains("Python testing")


class HTTPBinTest(WebTestCase):
    """Test case for HTTPBin.org functionality"""
    
    async def test_httpbin_get(self):
        """Test HTTPBin GET request page"""
        await self.navigate_to("https://httpbin.org/get")
        
        # Assert JSON response
        await self.assert_page_contains("origin")
        await self.assert_page_contains("headers")
        await self.assert_page_contains("url")
    
    async def test_httpbin_forms(self):
        """Test HTTPBin forms"""
        await self.navigate_to("https://httpbin.org/forms/post")
        
        # Fill form
        await self.fill('input[name="custname"]', "John Doe")
        await self.fill('input[name="custtel"]', "123-456-7890")
        await self.fill('input[name="custemail"]', "john@example.com")
        
        # Select dropdown
        await self.select_option('select[name="size"]', "large")
        
        # Check checkbox
        await self.check('input[name="topping"][value="bacon"]')
        
        # Submit form
        await self.click('input[type="submit"]')
        await self.wait_for_load_state("networkidle")
        
        # Assert form data was submitted
        await self.assert_page_contains("John Doe")
        await self.assert_page_contains("123-456-7890")
    
    async def test_httpbin_cookies(self):
        """Test HTTPBin cookies functionality"""
        await self.navigate_to("https://httpbin.org/cookies/set/testcookie/testvalue")
        
        # Assert cookie was set
        await self.assert_page_contains("testcookie")
        await self.assert_page_contains("testvalue")
    
    async def test_httpbin_redirect(self):
        """Test HTTPBin redirect functionality"""
        await self.navigate_to("https://httpbin.org/redirect/3")
        
        # Should redirect 3 times
        await self.wait_for_url("**/redirect/3")
        await self.assert_url_contains("redirect")


class GitHubTest(WebTestCase):
    """Test case for GitHub functionality"""
    
    async def test_github_homepage(self):
        """Test GitHub homepage"""
        await self.navigate_to("https://github.com")
        
        # Assert GitHub elements
        await self.assert_page_contains("GitHub")
        await self.assert_element_exists('input[placeholder*="Search"]')
        await self.assert_element_exists('a[href="/login"]')
    
    async def test_github_search(self):
        """Test GitHub search functionality"""
        await self.navigate_to("https://github.com")
        
        # Search for repositories
        search_input = 'input[placeholder*="Search"]'
        await self.fill(search_input, "playwright python")
        await self.press_key("Enter")
        
        # Wait for search results
        await self.wait_for_load_state("networkidle")
        
        # Assert search results
        await self.assert_url_contains("search")
        await self.assert_page_contains("playwright")
    
    async def test_github_trending(self):
        """Test GitHub trending page"""
        await self.navigate_to("https://github.com/trending")
        
        # Assert trending page elements
        await self.assert_page_contains("Trending")
        await self.assert_element_exists('[data-testid="trending-repos"]')


class MobileTest(WebTestCase):
    """Test case for mobile device testing"""
    
    async def setUp(self):
        """Setup mobile viewport"""
        await super().setUp()
        await self.emulate_mobile("iPhone 12")
    
    async def test_mobile_google(self):
        """Test Google on mobile"""
        await self.navigate_to("https://www.google.com")
        
        # Assert mobile elements
        await self.assert_element_exists('input[name="q"]')
        
        # Test mobile search
        await self.fill('input[name="q"]', "mobile testing")
        await self.press_key("Enter")
        await self.wait_for_load_state("networkidle")
        
        # Assert mobile search results
        await self.assert_page_contains("mobile testing")


async def run_web_tests():
    """Run the web tests"""
    # Create test suite
    suite = TestSuite("Web Tests")
    
    # Add test cases
    suite.add_test_case(GoogleSearchTest())
    suite.add_test_case(HTTPBinTest())
    suite.add_test_case(GitHubTest())
    suite.add_test_case(MobileTest())
    
    # Create test runner with rich reporter
    runner = TestRunner()
    runner.add_reporter(RichReporter())
    
    # Run tests
    result = await runner.run_async(suite)
    
    # Print summary
    print(f"\nWeb Test Summary:")
    print(f"Total Tests: {result.total_tests}")
    print(f"Passed: {result.passed_tests}")
    print(f"Failed: {result.failed_tests}")
    print(f"Errors: {result.error_tests}")
    print(f"Success Rate: {result.success_rate:.1f}%")
    print(f"Duration: {result.duration:.2f}s")
    
    return result


if __name__ == "__main__":
    asyncio.run(run_web_tests())
