import aiohttp
import json
import requests


class WebSearchTool:
    async def search(self, query: str):
        url = "https://www.searchapi.io/api/v1/search"
        params = {
          "engine": "google",
          "q": f"{query}",
            "api_key": "4abwHamAdBQR4wVtrc3fojN9",
        "gl": "by",
                "hl": "ru"
        }

        response = requests.get(url, params=params)
        print(response.text)
        data = response.json()

        result = {}

        if data.get("answer_box"):
            result = data.get("answer_box")
        elif data.get("ai_overview") and "error" not in data["ai_overview"]:
            pre_result = data.get("ai_overview")

            result["answer"] = pre_result["text_blocks"][0]["answer"]
            result["links"] = pre_result["reference_links"][0]

        elif data.get("knowledge_graph"):
            result = data.get("knowledge_graph")

            for key in result:
                print("\n", key, "\n")
                if isinstance(result[key], list):
                    for item in result[key]:
                        if isinstance(item, dict):
                            item.pop("image", None)

            result.pop("images", None)
        else:
            pre_result = data.get("organic_results")

            result = []

            result.append(pre_result[0])
            result.append(pre_result[2])
            result.append(pre_result[4])

            for item in result:
                item.pop("favicon", None)
                item.pop("thumbnail", None)

        print("\n", result, "\n")

        return result
