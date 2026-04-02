"""
Policy Change Scraper
Fetches recent government policy announcements and scheme updates
from official Indian government portals.
"""
import os
import json
import hashlib
from typing import Dict, Any, List, Optional
from datetime import datetime
from src.utils.logger import setup_logger

logger = setup_logger("PolicyScraper")

# ── Dependencies ──
try:
    import requests
    from bs4 import BeautifulSoup
    SCRAPING_AVAILABLE = True
except ImportError:
    SCRAPING_AVAILABLE = False
    logger.warning("requests/beautifulsoup4 not installed. Run: pip install requests beautifulsoup4")


# ── Known Government Portals ──
POLICY_SOURCES = {
    "india_gov": {
        "name": "National Portal of India",
        "url": "https://www.india.gov.in/news_lists?term_node_tid=702",
        "selector": "div.views-row",
        "title_selector": "span.field-content a",
        "date_selector": "span.date-display-single",
    },
    "pib": {
        "name": "Press Information Bureau",
        "url": "https://pib.gov.in/allRel.aspx",
        "selector": "ul.releases_list li",
        "title_selector": "a",
        "date_selector": "span.rel_date",
    },
    "myscheme": {
        "name": "MyScheme Portal",
        "url": "https://www.myscheme.gov.in/search",
        "selector": "div.scheme-card",
        "title_selector": "h3",
        "date_selector": "span.date",
    },
}


class PolicyScraper:
    """
    Scrapes government portals for recent policy changes and scheme updates.
    Results are cached to avoid hammering government servers.
    """

    def __init__(self, cache_dir: str = None):
        self.cache_dir = cache_dir or os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "cache", "policy_scraper"
        )
        os.makedirs(self.cache_dir, exist_ok=True)
        self.session = requests.Session() if SCRAPING_AVAILABLE else None
        if self.session:
            self.session.headers.update({
                "User-Agent": "JanSahayak-CivicBot/1.0 (Government Policy Monitor; +civic-assistance)"
            })

    @property
    def is_available(self) -> bool:
        return SCRAPING_AVAILABLE

    def _get_cache_path(self, source_key: str) -> str:
        return os.path.join(self.cache_dir, f"{source_key}_cache.json")

    def _is_cache_fresh(self, source_key: str, max_age_hours: int = 6) -> bool:
        """Check if cached results are still fresh."""
        cache_path = self._get_cache_path(source_key)
        if not os.path.exists(cache_path):
            return False
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            cached_time = datetime.fromisoformat(data.get("fetched_at", "2000-01-01"))
            age_hours = (datetime.now() - cached_time).total_seconds() / 3600
            return age_hours < max_age_hours
        except Exception:
            return False

    def _load_cache(self, source_key: str) -> Optional[Dict]:
        cache_path = self._get_cache_path(source_key)
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None

    def _save_cache(self, source_key: str, data: Dict):
        cache_path = self._get_cache_path(source_key)
        try:
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to save cache: {e}")

    def scrape_source(self, source_key: str, max_items: int = 10) -> Dict[str, Any]:
        """
        Scrape a specific government portal for recent updates.
        """
        if not self.is_available:
            return {
                "success": False,
                "error": "Scraping libraries not installed. Run: pip install requests beautifulsoup4",
                "source": source_key,
                "items": []
            }

        # Check cache first
        if self._is_cache_fresh(source_key):
            logger.info(f"Using cached results for {source_key}")
            cached = self._load_cache(source_key)
            if cached:
                return cached

        source = POLICY_SOURCES.get(source_key)
        if not source:
            return {
                "success": False,
                "error": f"Unknown source: {source_key}. Available: {list(POLICY_SOURCES.keys())}",
                "source": source_key,
                "items": []
            }

        try:
            logger.info(f"Scraping {source['name']} ({source['url']})...")
            response = self.session.get(source["url"], timeout=15)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")
            items = []

            elements = soup.select(source["selector"])[:max_items]
            for el in elements:
                title_el = el.select_one(source["title_selector"])
                date_el = el.select_one(source["date_selector"])

                if title_el:
                    title = title_el.get_text(strip=True)
                    link = title_el.get("href", "")
                    if link and not link.startswith("http"):
                        # Make relative URLs absolute
                        from urllib.parse import urljoin
                        link = urljoin(source["url"], link)

                    items.append({
                        "title": title,
                        "link": link,
                        "date": date_el.get_text(strip=True) if date_el else "Unknown",
                        "source": source["name"]
                    })

            result = {
                "success": True,
                "source": source_key,
                "source_name": source["name"],
                "items": items,
                "count": len(items),
                "fetched_at": datetime.now().isoformat()
            }

            # Cache the results
            self._save_cache(source_key, result)
            return result

        except requests.Timeout:
            logger.error(f"Timeout scraping {source['name']}")
            return {
                "success": False,
                "error": f"Timeout while fetching from {source['name']}",
                "source": source_key,
                "items": []
            }
        except Exception as e:
            logger.error(f"Scraping failed for {source['name']}: {e}")
            return {
                "success": False,
                "error": str(e),
                "source": source_key,
                "items": []
            }

    def scrape_all(self, max_items_per_source: int = 5) -> Dict[str, Any]:
        """Scrape all configured government portals."""
        all_results = {}
        total_items = 0

        for source_key in POLICY_SOURCES:
            result = self.scrape_source(source_key, max_items=max_items_per_source)
            all_results[source_key] = result
            if result.get("success"):
                total_items += result.get("count", 0)

        return {
            "success": True,
            "total_items": total_items,
            "sources_scraped": len(all_results),
            "results": all_results,
            "fetched_at": datetime.now().isoformat()
        }

    def search_updates(self, keyword: str, max_items: int = 10) -> List[Dict]:
        """
        Search across all cached/scraped results for a keyword.
        """
        matches = []
        keyword_lower = keyword.lower()

        for source_key in POLICY_SOURCES:
            cached = self._load_cache(source_key)
            if not cached or not cached.get("items"):
                # Try scraping if no cache
                cached = self.scrape_source(source_key, max_items=max_items)

            for item in cached.get("items", []):
                if keyword_lower in item.get("title", "").lower():
                    matches.append(item)

        return matches[:max_items]


# Module-level singleton
policy_scraper = PolicyScraper()
