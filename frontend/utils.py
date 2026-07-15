import os

import requests

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")


def api():
    return API_BASE_URL.rstrip("/")


def handle_response(response):
    if response.ok:
        if response.status_code == 204:
            return None
        return response.json()
    try:
        detail = response.json().get("detail", response.text)
    except Exception:
        detail = response.text
    raise RuntimeError(detail)

