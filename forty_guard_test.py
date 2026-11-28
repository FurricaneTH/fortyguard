"""
FortyGuard Temperature API - first test script
Combines the Quickstart examples: submits a heatmap request, polls the task
status until it finishes, saves the result to a JSON file and measures
elapsed time (useful for feedback).

Before running (in the terminal):
    pip3 install requests
    export FORTYGUARD_API_KEY="your_api_key_here"
    python3 fortyguard_test.py
"""

import json
import os
import sys
import time

import requests

BASE_URL = "https://api.fortyguard.com/v1"

# The API key is read from an environment variable, not hardcoded
API_KEY = os.environ.get("FORTYGUARD_API_KEY")
if not API_KEY:
    sys.exit("Error: FORTYGUARD_API_KEY environment variable is not set.")

HEADERS = {
    "api-key": API_KEY,
    "Content-Type": "application/json",
}

# Area: downtown Phoenix, Arizona (~1.3 x 1.4 km, well under the 10 sq mi limit)
# GeoJSON order is [longitude, latitude]. First and last points are identical (closed polygon).
payload = {
    "polygon_aoi": {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {},
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[
                        [-112.0800, 33.4420],
                        [-112.0660, 33.4420],
                        [-112.0660, 33.4550],
                        [-112.0800, 33.4550],
                        [-112.0800, 33.4420],
                    ]],
                },
            }
        ],
    },
    # July afternoon: when temperature differences are most visible
    "date_time": {
        "start_date": "2025-07-15",
        "start_time": "14:00",
        "filter_type": 1,  # 1 = single hour
    },
    "granularity": 60,  # meters: 20, 60, 80 or 100
}


def main():
    t0 = time.time()

    # --- Step 1: submit the request ---
    print("Submitting heatmap request...")
    resp = requests.post(f"{BASE_URL}/heatmap", headers=HEADERS, json=payload, timeout=60)
    print(f"HTTP status code: {resp.status_code} ({time.time() - t0:.1f} s)")

    if resp.status_code != 200:
        print("Request failed. Server response:")
        print(resp.text)
        sys.exit(1)

    submit_json = resp.json()
    activity_id = submit_json["data"]["activity_id"]
    print(f"Task created. activity_id: {activity_id}")

    # --- Step 2: poll the task status until it finishes ---
    status_json = None
    for _ in range(120):  # up to ~10 minutes
        s = requests.get(f"{BASE_URL}/status/{activity_id}", headers=HEADERS, timeout=60)
        if s.status_code != 200:
            print(f"Status check failed ({s.status_code}): {s.text}")
            sys.exit(1)

        status_json = s.json()
        status = str(status_json["data"]["status"]).lower()
        elapsed = time.time() - t0

        if status in ("completed", "succeeded"):
            print(f"Task completed! Total time: {elapsed:.1f} s")
            break
        if status in ("failed", "error"):
            print(f"Task failed ({elapsed:.1f} s). Response:")
            print(json.dumps(status_json, indent=2, ensure_ascii=False))
            sys.exit(1)

        print(f"  [{elapsed:5.1f} s] status: {status} ... waiting")
        time.sleep(5)
    else:
        sys.exit("Task did not complete within 10 minutes.")

    # --- Step 3: save and summarize the result ---
    out_file = "fortyguard_result.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(status_json, f, indent=2, ensure_ascii=False)
    print(f"\nFull response saved to: {out_file}")

    data = status_json.get("data", {})
    print("Keys in 'data':", list(data.keys()))
    result = data.get("result")
    if isinstance(result, dict):
        print("Keys in 'result':", list(result.keys()))


if __name__ == "__main__":
    main()
