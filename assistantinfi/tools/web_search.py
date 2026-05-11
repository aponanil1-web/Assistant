"""
Infinity AI — Web Search
Real-time web search using DuckDuckGo or Search APIs.
"""

import os


class WebSearcher:
    """Web search engine with multiple backends."""

    def __init__(self, max_results: int = 5):
        self.max_results = max_results
        self._backend = None
        self._detect_backend()

    def _detect_backend(self):
        """Detect available search backend."""
        try:
            from duckduckgo_search import DDGS
            self._backend = "ddg"
        except ImportError:
            self._backend = None

    def search(self, query: str, max_results: int = None) -> str:
        """Perform web search and return formatted results."""
        max_results = max_results or self.max_results

        if self._backend == "ddg":
            return self._search_ddg(query, max_results)
        else:
            return "❌ Web search unavailable. Install: pip install duckduckgo-search"

    def _search_ddg(self, query: str, max_results: int) -> str:
        """Search using DuckDuckGo."""
        try:
            from duckduckgo_search import DDGS

            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))

            if not results:
                return f"No results found for '{query}'."

            summary = f"🔍 Search results for '{query}':\n\n"
            for i, r in enumerate(results, 1):
                title = r.get("title", "No title")
                body = r.get("body", "")[:200]
                link = r.get("href", "")
                summary += f"{i}. **{title}**\n   {body}...\n   🔗 {link}\n\n"

            return summary

        except Exception as e:
            return f"❌ Search error: {e}"

    def search_news(self, query: str, max_results: int = 5) -> str:
        """Search for news articles."""
        try:
            from duckduckgo_search import DDGS

            with DDGS() as ddgs:
                results = list(ddgs.news(query, max_results=max_results))

            if not results:
                return f"No news found for '{query}'."

            summary = f"📰 News for '{query}':\n\n"
            for i, r in enumerate(results, 1):
                title = r.get("title", "")
                body = r.get("body", "")[:150]
                source = r.get("source", "")
                summary += f"{i}. **{title}** ({source})\n   {body}...\n\n"

            return summary

        except Exception as e:
            return f"❌ News search error: {e}"
