import requests

print("--- Test 1: Homepage ---")
try:
    r = requests.get("http://127.0.0.1:5000/", timeout=5)
    print(f"OK: status={r.status_code}, len={len(r.text)}")
except Exception as e:
    print(f"FAIL: {e}")

print("\n--- Test 2: Config ---")
try:
    r = requests.get("http://127.0.0.1:5000/api/config", timeout=5)
    d = r.json()
    print(f"OK: success={d['success']}, model={d['config']['llm']['model']}")
except Exception as e:
    print(f"FAIL: {e}")

print("\n--- Test 3: Futures ---")
try:
    r = requests.get("http://127.0.0.1:5000/api/futures", timeout=5)
    d = r.json()
    print(f"OK: {len(d['futures'])} futures, {len(d['sector_stocks'])} sectors")
except Exception as e:
    print(f"FAIL: {e}")

print("\n--- Test 4: Scheduler ---")
try:
    r = requests.get("http://127.0.0.1:5000/api/scheduler/status", timeout=5)
    d = r.json()
    print(f"OK: running={d['scheduler']['running']}")
except Exception as e:
    print(f"FAIL: {e}")

print("\n--- Test 5: Events (Polymarket API) ---")
try:
    r = requests.get("http://127.0.0.1:5000/api/events", timeout=60)
    d = r.json()
    print(f"OK: {d['count']} events found")
    for e in d['events'][:5]:
        print(f"  ${e['volume_24hr']:>10,.0f} | {e['title'][:60]}")
except Exception as e:
    print(f"FAIL: {e}")

print("\nAll tests done!")
