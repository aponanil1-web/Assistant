"""
Infinity AI — Browser Controller
Automates browser actions using Selenium or Playwright.
"""

import time


class BrowserController:
    """Controls browser for web automation tasks."""

    def __init__(self):
        self.driver = None
        self._backend = None
        self._detect_backend()

    def _detect_backend(self):
        """Detect available browser automation backend."""
        try:
            from selenium import webdriver
            self._backend = "selenium"
        except ImportError:
            try:
                from playwright.sync_api import sync_playwright
                self._backend = "playwright"
            except ImportError:
                self._backend = None

    def open_url(self, url: str) -> str:
        """Open a URL in the browser."""
        if not url.startswith(("http://", "https://")):
            url = f"https://{url}"

        if self._backend == "selenium":
            return self._open_selenium(url)
        elif self._backend == "playwright":
            return self._open_playwright(url)
        else:
            # Fallback: use system browser
            import subprocess
            try:
                subprocess.Popen(f'start {url}', shell=True)
                return f"✅ Opening {url} in default browser..."
            except Exception as e:
                return f"❌ Could not open URL: {e}"

    def _open_selenium(self, url: str) -> str:
        """Open URL using Selenium."""
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options

            if not self.driver:
                options = Options()
                options.add_argument("--start-maximized")
                self.driver = webdriver.Chrome(options=options)

            self.driver.get(url)
            return f"✅ Opened: {url}"
        except Exception as e:
            return f"❌ Selenium error: {e}"

    def _open_playwright(self, url: str) -> str:
        """Open URL using Playwright."""
        try:
            from playwright.sync_api import sync_playwright

            with sync_playwright() as p:
                browser = p.chromium.launch(headless=False)
                page = browser.new_page()
                page.goto(url)
                time.sleep(3)
                return f"✅ Opened: {url}"
        except Exception as e:
            return f"❌ Playwright error: {e}"

    def search_google(self, query: str) -> str:
        """Search Google for a query."""
        import subprocess
        url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        try:
            subprocess.Popen(f'start {url}', shell=True)
            return f"✅ Searching Google for: {query}"
        except Exception as e:
            return f"❌ Search error: {e}"

    def close(self):
        """Close the browser."""
        if self.driver:
            try:
                self.driver.quit()
                self.driver = None
                return "✅ Browser closed."
            except Exception:
                pass
        return "No browser to close."
