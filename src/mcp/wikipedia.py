import requests
from typing import Dict, Optional


class WikipediaTool:
    def __init__(self):
        self.name = "wikipedia"
        self.description = "Get structured information from Wikipedia"
        self.base_url = "https://en.wikipedia.org/api/rest_v1/page/summary/"

    async def get_summary(self, topic: str) -> Optional[Dict]:
        """Get Wikipedia summary for a topic"""
        try:
            response = requests.get(f"{self.base_url}{topic}")
            if response.status_code == 200:
                data = response.json()
                return {
                    "title": data.get("title", ""),
                    "extract": data.get("extract", ""),
                    "url": data.get("content_urls", {}).get("desktop", {}).get("page", "")
                }
            return None
        except Exception as e:
            print(f"Wikipedia error: {e}")
            return None

    async def search(self, query: str) -> list:
        """Search Wikipedia for topics"""
        try:
            url = f"https://en.wikipedia.org/w/api.php"
            params = {
                "action": "opensearch",
                "search": query,
                "limit": 5,
                "namespace": 0,
                "format": "json"
            }
            response = requests.get(url, params=params)
            data = response.json()

            results = []
            for i in range(min(len(data[1]), len(data[2]), len(data[3]))):
                results.append({
                    "title": data[1][i],
                    "description": data[2][i],
                    "url": data[3][i]
                })
            return results
        except Exception as e:
            print(f"Wikipedia search error: {e}")
            return []