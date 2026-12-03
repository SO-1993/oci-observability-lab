"""Simulates visitors using the ticket API so there is always data to observe."""
import os, random, time, uuid
import requests

BASE = os.environ.get("APP_URL", "http://127.0.0.1:8080")


def visit():
    s = str(uuid.uuid4())[:8]
    requests.get(f"{BASE}/shows", params={"session": s}, timeout=5)
    if random.random() < 0.45:
        price = round(random.uniform(15, 90), 2)
        requests.post(f"{BASE}/seats", json={"session": s, "price": price}, timeout=5)
        if random.random() < 0.55:
            requests.post(f"{BASE}/checkout", json={"session": s, "price": price}, timeout=5)


while True:
    try:
        visit()
    except requests.RequestException as e:
        print("app not reachable:", e, flush=True)
    time.sleep(random.uniform(0.5, 2.5))