"""
Web testing capabilities with Playwright - Modern, Fast & Reliable
"""

import asyncio
from typing import Any, Dict, List, Optional, Union

try:
    from playwright.async_api import async_playwright, Browser, BrowserContext, Page, Locator
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    # Create dummy classes for when Playwright is not available
    class async_playwright:
        pass
    class Browser:
        pass
    class BrowserContext:
        pass
    class Page:
        pass
    class Locator:
        pass

from ..core.test_case import AsyncTestCase


class WebTestCase(AsyncTestCase):
    """
    Base class for web testing with Playwright - Modern, fast, and reliable
    """
    
    def __init__(self, 
                 browser: str = "chromium",
                 headless: bool = True,
                 viewport: Optional[Dict[str, int]] = None,
                 timeout: int = 30000):
        super().__init__()
        self.browser_name = browser
        self.headless = headless
        self.viewport = viewport or {"width": 1280, "height": 720}
        self.timeout = timeout
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
    
    async def setUp(self) -> None:
        """Setup before each test"""
        await super().setUp()
        self.playwright = await async_playwright().start()
        
        # Launch browser
        if self.browser_name.lower() == "chromium":
            self.browser = await self.playwright.chromium.launch(headless=self.headless)
        elif self.browser_name.lower() == "firefox":
            self.browser = await self.playwright.firefox.launch(headless=self.headless)
        elif self.browser_name.lower() == "webkit":
            self.browser = await self.playwright.webkit.launch(headless=self.headless)
        else:
            raise ValueError(f"Unsupported browser: {self.browser_name}")
        
        # Create context and page
        self.context = await self.browser.new_context(viewport=self.viewport)
        self.page = await self.context.new_page()
        self.page.set_default_timeout(self.timeout)
    
    async def tearDown(self) -> None:
        """Cleanup after each test"""
        if self.page:
            await self.page.close()
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        await super().tearDown()
    
    # Navigation methods
    async def navigate_to(self, url: str) -> None:
        """Navigate to a URL"""
        await self.page.goto(url)
    
    async def get_current_url(self) -> str:
        """Get the current URL"""
        return self.page.url
    
    async def get_page_title(self) -> str:
        """Get the page title"""
        return await self.page.title()
    
    async def refresh_page(self) -> None:
        """Refresh the current page"""
        await self.page.reload()
    
    async def go_back(self) -> None:
        """Go back in browser history"""
        await self.page.go_back()
    
    async def go_forward(self) -> None:
        """Go forward in browser history"""
        await self.page.go_forward()
    
    # Element finding methods (Playwright's modern locator API)
    def locator(self, selector: str) -> Locator:
        """Get a locator for an element"""
        return self.page.locator(selector)
    
    def get_by_role(self, role: str, name: Optional[str] = None) -> Locator:
        """Get element by accessibility role"""
        return self.page.get_by_role(role, name=name)
    
    def get_by_text(self, text: str, exact: bool = False) -> Locator:
        """Get element by text content"""
        return self.page.get_by_text(text, exact=exact)
    
    def get_by_placeholder(self, placeholder: str) -> Locator:
        """Get element by placeholder text"""
        return self.page.get_by_placeholder(placeholder)
    
    def get_by_label(self, label: str) -> Locator:
        """Get element by label text"""
        return self.page.get_by_label(label)
    
    def get_by_test_id(self, test_id: str) -> Locator:
        """Get element by test ID"""
        return self.page.get_by_test_id(test_id)
    
    # Element interaction methods
    async def click(self, selector: str) -> None:
        """Click an element"""
        await self.page.click(selector)
    
    async def click_by_text(self, text: str) -> None:
        """Click element by text"""
        await self.page.get_by_text(text).click()
    
    async def click_by_role(self, role: str, name: Optional[str] = None) -> None:
        """Click element by role"""
        await self.page.get_by_role(role, name=name).click()
    
    async def fill(self, selector: str, text: str) -> None:
        """Fill an input field"""
        await self.page.fill(selector, text)
    
    async def fill_by_placeholder(self, placeholder: str, text: str) -> None:
        """Fill input by placeholder"""
        await self.page.get_by_placeholder(placeholder).fill(text)
    
    async def type_text(self, selector: str, text: str, delay: int = 0) -> None:
        """Type text with optional delay between keystrokes"""
        await self.page.type(selector, text, delay=delay)
    
    async def press_key(self, key: str) -> None:
        """Press a key"""
        await self.page.keyboard.press(key)
    
    async def select_option(self, selector: str, value: str) -> None:
        """Select an option from a dropdown"""
        await self.page.select_option(selector, value)
    
    async def check(self, selector: str) -> None:
        """Check a checkbox"""
        await self.page.check(selector)
    
    async def uncheck(self, selector: str) -> None:
        """Uncheck a checkbox"""
        await self.page.uncheck(selector)
    
    async def hover(self, selector: str) -> None:
        """Hover over an element"""
        await self.page.hover(selector)
    
    async def double_click(self, selector: str) -> None:
        """Double click an element"""
        await self.page.dblclick(selector)
    
    async def right_click(self, selector: str) -> None:
        """Right click an element"""
        await self.page.click(selector, button="right")
    
    async def drag_and_drop(self, source_selector: str, target_selector: str) -> None:
        """Drag and drop an element"""
        await self.page.drag_and_drop(source_selector, target_selector)
    
    # Scrolling methods
    async def scroll_to_element(self, selector: str) -> None:
        """Scroll to an element"""
        await self.page.locator(selector).scroll_into_view_if_needed()
    
    async def scroll_to_bottom(self) -> None:
        """Scroll to bottom of page"""
        await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    
    async def scroll_to_top(self) -> None:
        """Scroll to top of page"""
        await self.page.evaluate("window.scrollTo(0, 0)")
    
    # Wait methods (Playwright's auto-waiting is much better than Selenium)
    async def wait_for_element(self, selector: str, timeout: Optional[int] = None) -> None:
        """Wait for an element to be present"""
        timeout = timeout or self.timeout
        await self.page.wait_for_selector(selector, timeout=timeout)
    
    async def wait_for_element_visible(self, selector: str, timeout: Optional[int] = None) -> None:
        """Wait for an element to be visible"""
        timeout = timeout or self.timeout
        await self.page.wait_for_selector(selector, state="visible", timeout=timeout)
    
    async def wait_for_element_hidden(self, selector: str, timeout: Optional[int] = None) -> None:
        """Wait for an element to be hidden"""
        timeout = timeout or self.timeout
        await self.page.wait_for_selector(selector, state="hidden", timeout=timeout)
    
    async def wait_for_text(self, text: str, timeout: Optional[int] = None) -> None:
        """Wait for text to appear on the page"""
        timeout = timeout or self.timeout
        await self.page.wait_for_selector(f"text={text}", timeout=timeout)
    
    async def wait_for_url(self, url_pattern: str, timeout: Optional[int] = None) -> None:
        """Wait for URL to match pattern"""
        timeout = timeout or self.timeout
        await self.page.wait_for_url(url_pattern, timeout=timeout)
    
    async def wait_for_load_state(self, state: str = "networkidle", timeout: Optional[int] = None) -> None:
        """Wait for page load state"""
        timeout = timeout or self.timeout
        await self.page.wait_for_load_state(state, timeout=timeout)
    
    # Assertion methods
    async def assert_element_exists(self, selector: str, message: Optional[str] = None) -> None:
        """Assert that an element exists"""
        try:
            await self.page.wait_for_selector(selector, timeout=1000)
        except Exception:
            msg = message or f"Element not found: {selector}"
            raise AssertionError(msg)
    
    async def assert_element_not_exists(self, selector: str, message: Optional[str] = None) -> None:
        """Assert that an element does not exist"""
        try:
            await self.page.wait_for_selector(selector, timeout=1000)
            msg = message or f"Element should not exist: {selector}"
            raise AssertionError(msg)
        except Exception:
            pass  # Element doesn't exist, which is what we want
    
    async def assert_element_visible(self, selector: str, message: Optional[str] = None) -> None:
        """Assert that an element is visible"""
        try:
            await self.page.wait_for_selector(selector, state="visible", timeout=1000)
        except Exception:
            msg = message or f"Element is not visible: {selector}"
            raise AssertionError(msg)
    
    async def assert_element_hidden(self, selector: str, message: Optional[str] = None) -> None:
        """Assert that an element is hidden"""
        try:
            await self.page.wait_for_selector(selector, state="hidden", timeout=1000)
        except Exception:
            msg = message or f"Element should be hidden: {selector}"
            raise AssertionError(msg)
    
    async def assert_text_content(self, selector: str, expected_text: str, message: Optional[str] = None) -> None:
        """Assert that an element has the expected text content"""
        try:
            element = self.page.locator(selector)
            actual_text = await element.text_content()
            if actual_text != expected_text:
                msg = message or f"Expected text '{expected_text}', but got '{actual_text}'"
                raise AssertionError(msg)
        except Exception as e:
            msg = message or f"Element not found or error: {selector} - {e}"
            raise AssertionError(msg)
    
    async def assert_text_contains(self, selector: str, expected_text: str, message: Optional[str] = None) -> None:
        """Assert that an element contains the expected text"""
        try:
            element = self.page.locator(selector)
            actual_text = await element.text_content()
            if expected_text not in actual_text:
                msg = message or f"Expected text to contain '{expected_text}', but got '{actual_text}'"
                raise AssertionError(msg)
        except Exception as e:
            msg = message or f"Element not found or error: {selector} - {e}"
            raise AssertionError(msg)
    
    async def assert_attribute(self, selector: str, attribute: str, expected_value: str, message: Optional[str] = None) -> None:
        """Assert that an element has the expected attribute value"""
        try:
            element = self.page.locator(selector)
            actual_value = await element.get_attribute(attribute)
            if actual_value != expected_value:
                msg = message or f"Expected attribute '{attribute}' to be '{expected_value}', but got '{actual_value}'"
                raise AssertionError(msg)
        except Exception as e:
            msg = message or f"Element not found or error: {selector} - {e}"
            raise AssertionError(msg)
    
    async def assert_url_contains(self, expected_url_fragment: str, message: Optional[str] = None) -> None:
        """Assert that the current URL contains the expected fragment"""
        current_url = await self.get_current_url()
        if expected_url_fragment not in current_url:
            msg = message or f"Expected URL to contain '{expected_url_fragment}', but got '{current_url}'"
            raise AssertionError(msg)
    
    async def assert_title_contains(self, expected_title_fragment: str, message: Optional[str] = None) -> None:
        """Assert that the page title contains the expected fragment"""
        current_title = await self.get_page_title()
        if expected_title_fragment not in current_title:
            msg = message or f"Expected title to contain '{expected_title_fragment}', but got '{current_title}'"
            raise AssertionError(msg)
    
    async def assert_page_contains(self, expected_text: str, message: Optional[str] = None) -> None:
        """Assert that the page contains the expected text"""
        try:
            await self.page.wait_for_selector(f"text={expected_text}", timeout=1000)
        except Exception:
            msg = message or f"Expected page to contain '{expected_text}'"
            raise AssertionError(msg)
    
    # Advanced Playwright features
    async def take_screenshot(self, filename: str, full_page: bool = False) -> None:
        """Take a screenshot"""
        await self.page.screenshot(path=filename, full_page=full_page)
    
    async def record_video(self, filename: str) -> None:
        """Start recording video (call stop_recording_video to save)"""
        await self.page.video.save_as(filename)
    
    async def mock_network(self, url_pattern: str, response_data: Dict[str, Any]) -> None:
        """Mock network requests"""
        await self.page.route(url_pattern, lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body=str(response_data)
        ))
    
    async def intercept_requests(self, url_pattern: str) -> List[Dict[str, Any]]:
        """Intercept and collect network requests"""
        requests = []
        await self.page.route(url_pattern, lambda route: requests.append({
            "url": route.request.url,
            "method": route.request.method,
            "headers": route.request.headers,
            "post_data": route.request.post_data
        }))
        return requests
    
    async def get_element_text(self, selector: str) -> str:
        """Get text from an element"""
        element = self.page.locator(selector)
        return await element.text_content()
    
    async def get_element_attribute(self, selector: str, attribute: str) -> Optional[str]:
        """Get attribute value from an element"""
        element = self.page.locator(selector)
        return await element.get_attribute(attribute)
    
    async def is_element_visible(self, selector: str) -> bool:
        """Check if an element is visible"""
        try:
            element = self.page.locator(selector)
            return await element.is_visible()
        except Exception:
            return False
    
    async def is_element_enabled(self, selector: str) -> bool:
        """Check if an element is enabled"""
        try:
            element = self.page.locator(selector)
            return await element.is_enabled()
        except Exception:
            return False
    
    async def is_element_checked(self, selector: str) -> bool:
        """Check if a checkbox/radio is checked"""
        try:
            element = self.page.locator(selector)
            return await element.is_checked()
        except Exception:
            return False
    
    # Mobile device testing
    async def emulate_mobile(self, device: str = "iPhone 12") -> None:
        """Emulate a mobile device"""
        await self.page.set_viewport_size({"width": 375, "height": 667})
        await self.context.set_geolocation({"latitude": 37.7749, "longitude": -122.4194})
    
    # Performance testing
    async def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics"""
        return await self.page.evaluate("""
            () => {
                const navigation = performance.getEntriesByType('navigation')[0];
                return {
                    loadTime: navigation.loadEventEnd - navigation.loadEventStart,
                    domContentLoaded: navigation.domContentLoadedEventEnd - navigation.domContentLoadedEventStart,
                    firstPaint: performance.getEntriesByName('first-paint')[0]?.startTime || 0,
                    firstContentfulPaint: performance.getEntriesByName('first-contentful-paint')[0]?.startTime || 0
                };
            }
        """)
    
    # Accessibility testing
    async def get_accessibility_tree(self) -> Dict[str, Any]:
        """Get accessibility tree for testing"""
        return await self.page.accessibility.snapshot()
    
    async def assert_accessible_name(self, selector: str, expected_name: str, message: Optional[str] = None) -> None:
        """Assert element has expected accessible name"""
        element = self.page.locator(selector)
        actual_name = await element.get_attribute("aria-label") or await element.text_content()
        if actual_name != expected_name:
            msg = message or f"Expected accessible name '{expected_name}', but got '{actual_name}'"
            raise AssertionError(msg)
