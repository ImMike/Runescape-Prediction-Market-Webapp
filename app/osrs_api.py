import httpx
from typing import Optional, Dict, List
from datetime import datetime
import feedparser

# OSRS Wiki API
OSRS_API_BASE = "https://prices.runescape.wiki/api/v1/osrs"
USER_AGENT = "RSMarket-PredictionPlatform - Discord: YourDiscord"


class OSRSPriceAPI:
    """Client for OSRS Wiki Prices API"""
    
    def __init__(self):
        self.headers = {"User-Agent": USER_AGENT}
        self._item_mapping: Optional[Dict] = None
    
    async def get_latest_prices(self, item_id: Optional[int] = None) -> Dict:
        """Get latest prices for all items or specific item"""
        async with httpx.AsyncClient() as client:
            url = f"{OSRS_API_BASE}/latest"
            if item_id:
                url += f"?id={item_id}"
            
            response = await client.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()
    
    async def get_item_mapping(self) -> List[Dict]:
        """Get item ID to name mapping"""
        if self._item_mapping:
            return self._item_mapping
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{OSRS_API_BASE}/mapping",
                headers=self.headers
            )
            response.raise_for_status()
            self._item_mapping = response.json()
            return self._item_mapping
    
    async def search_items(self, query: str, limit: int = 10) -> List[Dict]:
        """Search items by name"""
        mapping = await self.get_item_mapping()
        query_lower = query.lower()
        
        results = [
            item for item in mapping
            if query_lower in item.get("name", "").lower()
        ]
        
        # Sort by relevance (exact match first, then by name length)
        results.sort(key=lambda x: (
            not x.get("name", "").lower().startswith(query_lower),
            len(x.get("name", ""))
        ))
        
        return results[:limit]
    
    async def get_item_timeseries(
        self, 
        item_id: int, 
        timestep: str = "6h"
    ) -> Dict:
        """Get price history for an item"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{OSRS_API_BASE}/timeseries",
                params={"id": item_id, "timestep": timestep},
                headers=self.headers
            )
            response.raise_for_status()
            return response.json()
    
    async def get_5m_prices(self, timestamp: Optional[int] = None) -> Dict:
        """Get 5-minute average prices"""
        async with httpx.AsyncClient() as client:
            url = f"{OSRS_API_BASE}/5m"
            if timestamp:
                url += f"?timestamp={timestamp}"
            
            response = await client.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()


class OSRSNewsAPI:
    """Fetch news from Reddit and Wiki"""
    
    REDDIT_RSS = "https://www.reddit.com/r/2007scape/.rss"
    WIKI_UPDATES = "https://oldschool.runescape.wiki/w/Template:Old_School_RuneScape_Wiki/Recent_Updates"
    
    async def get_reddit_posts(self, limit: int = 20) -> List[Dict]:
        """Fetch recent posts from r/2007scape"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    self.REDDIT_RSS,
                    headers={"User-Agent": USER_AGENT},
                    follow_redirects=True
                )
                response.raise_for_status()
                
                feed = feedparser.parse(response.text)
                
                posts = []
                for entry in feed.entries[:limit]:
                    posts.append({
                        "source": "reddit",
                        "title": entry.get("title", ""),
                        "url": entry.get("link", ""),
                        "content": entry.get("summary", "")[:500],
                        "published_at": datetime(*entry.published_parsed[:6]) if hasattr(entry, 'published_parsed') and entry.published_parsed else None
                    })
                
                return posts
        except Exception as e:
            print(f"Error fetching Reddit posts: {e}")
            return []
    
    async def get_wiki_updates(self) -> List[Dict]:
        """Fetch recent game updates from OSRS Wiki"""
        try:
            async with httpx.AsyncClient() as client:
                # Fetch the wiki page
                response = await client.get(
                    "https://oldschool.runescape.wiki/api.php",
                    params={
                        "action": "parse",
                        "page": "Game_updates",
                        "format": "json",
                        "prop": "text"
                    },
                    headers={"User-Agent": USER_AGENT}
                )
                response.raise_for_status()
                data = response.json()
                
                # Return parsed updates (simplified - in production you'd parse HTML)
                return [{
                    "source": "wiki",
                    "title": "Game Updates",
                    "url": "https://oldschool.runescape.wiki/w/Game_updates",
                    "content": "Check the wiki for recent game updates",
                    "published_at": datetime.utcnow()
                }]
        except Exception as e:
            print(f"Error fetching wiki updates: {e}")
            return []


# Singleton instances
osrs_price_api = OSRSPriceAPI()
osrs_news_api = OSRSNewsAPI()

