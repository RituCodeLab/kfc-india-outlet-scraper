from __future__ import annotations
import json, os, re, sys
from pathlib import Path
from typing import Any
import requests
from dotenv import load_dotenv

load_dotenv()
API_URL = os.getenv("KFC_API_URL", "").strip()
API_METHOD = os.getenv("KFC_API_METHOD", "GET").upper()
API_PARAMS = json.loads(os.getenv("KFC_API_PARAMS", "{}"))
API_HEADERS = json.loads(os.getenv("KFC_API_HEADERS", "{}"))
API_BODY = os.getenv("KFC_API_BODY", "").strip()
RESPONSE_FILE = Path(os.getenv("RESPONSE_FILE", "response.txt"))
OUTPUT_FILE = os.getenv("OUTPUT_FILE", "kfc_india_restaurants.csv")

ID_KEYS = {"outlet_id", "outletid", "store_id", "storeid", "restaurant_id", "restaurantid"}
NAME_KEYS = {"name", "outlet_name", "store_name", "restaurant_name", "title"}
ADDRESS_KEYS = {"address", "formatted_address", "full_address", "address_line"}
CITY_KEYS = {"city", "city_name", "locality", "town"}

def walk_records(value: Any):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk_records(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk_records(child)

def first_value(record, keys):
    for key, value in record.items():
        if str(key).lower() in keys and value not in (None, ""):
            return value
    return ""

def normalize_json(data):
    outlets = {}
    for record in walk_records(data):
        outlet_id = first_value(record, ID_KEYS)
        if outlet_id:
            outlet_id = str(outlet_id).strip()
            outlets[outlet_id] = {
                "outlet_id": outlet_id,
                "name": first_value(record, NAME_KEYS),
                "address": first_value(record, ADDRESS_KEYS),
                "city": first_value(record, CITY_KEYS),
            }
    return list(outlets.values())

def normalize_text(text):
    pattern = r""" + "r'''["']outlet_id["']\\s*:\\s*[\"']?([A-Za-z0-9_-]+)'''" + r"""
    ids = sorted(set(re.findall(pattern, text, flags=re.IGNORECASE)))
    return [{"outlet_id": x, "name": "", "address": "", "city": ""} for x in ids]

def fetch_response():
    if not API_URL:
        if RESPONSE_FILE.exists():
            print(f"Reading saved response: {RESPONSE_FILE}")
            return RESPONSE_FILE.read_text(encoding="utf-8", errors="replace")
        raise RuntimeError("KFC_API_URL is empty. Configure the verified outlet-list API in .env; see README.md.")
    headers = {"User-Agent": "Mozilla/5.0", "Accept": "*/*", **API_HEADERS}
    response = requests.request(API_METHOD, API_URL, headers=headers, params=API_PARAMS or None, data=API_BODY or None, timeout=40)
    response.raise_for_status()
    return response.text

def main():
    try:
        raw = fetch_response()
    except (requests.RequestException, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
    try:
        rows = normalize_json(json.loads(raw))
    except json.JSONDecodeError:
        rows = normalize_text(raw)
    if not rows:
        print("No outlet IDs found. This may not be the master outlet-list endpoint.")
        raise SystemExit(2)
    import pandas as pd
    df = pd.DataFrame(rows).drop_duplicates(subset=["outlet_id"])
    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
    print(f"Unique outlet IDs found: {len(df)}")
    print(f"CSV saved to: {Path(OUTPUT_FILE).resolve()}")
    print("Count covers only the records returned by this configured request.")

if __name__ == "__main__":
    main()
