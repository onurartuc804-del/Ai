import os
import requests


TAVILY_URL = "https://api.tavily.com/search"


def search_web(query):
    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise RuntimeError(
            "TAVILY_API_KEY Render ortam değişkenlerinde bulunamadı."
        )

    response = requests.post(
        TAVILY_URL,
        json={
            "api_key": api_key,
            "query": query,
            "search_depth": "basic",
            "max_results": 5,
            "include_answer": True
        },
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    return {
        "answer": data.get("answer", ""),
        "results": [
            {
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("content", "")
            }
            for item in data.get("results", [])
        ]
    }
