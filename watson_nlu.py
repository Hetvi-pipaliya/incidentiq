"""IBM Watson Natural Language Understanding: keywords and entities from incident text."""
import os, requests


def analyze(text):
    url, key = os.getenv("WATSON_NLU_URL"), os.getenv("WATSON_NLU_APIKEY")
    if not (url and key):
        return {"status": "not_configured", "keywords": [], "entities": []}
    try:
        r = requests.post(
            f"{url.rstrip('/')}/v1/analyze", params={"version": "2022-04-07"},
            auth=("apikey", key), timeout=10,
            json={"text": text, "language": "en",
                  "features": {"keywords": {"limit": 5}, "entities": {"limit": 5}}})
        r.raise_for_status()
        d = r.json()
    except (requests.RequestException, ValueError):
        return {"status": "unavailable", "keywords": [], "entities": []}
    return {"status": "ok",
            "keywords": [k["text"] for k in d.get("keywords", [])],
            "entities": [e["text"] for e in d.get("entities", [])]}
