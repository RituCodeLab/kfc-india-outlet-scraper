# KFC India Outlet Scraper

A Python starter for extracting and deduplicating KFC outlet records from the KFC India locator's network response.

## Current status
This is an API-discovery starter, not yet a verified complete India-wide scraper. In the supplied DevTools screenshot, curlGetBusinessHour.php returned markup containing outlet_id values and opening-hour text. That looks like a business-hours response; it has not been confirmed as the master endpoint listing every restaurant.

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Identify the right API
1. Open https://restaurants.kfc.co.in/
2. Open DevTools > Network > Fetch/XHR.
3. Clear the request list and reload the locator.
4. Search a city or move the map, then inspect requests whose Response contains outlet names, addresses, coordinates, or a list of outlet IDs.
5. In Headers, copy the Request URL and note the method, query parameters and payload.
6. Right-click the request > Copy > Copy as cURL if needed.
7. Do not share or commit cookies, bearer tokens, or other session secrets.
Do not assume curlGetBusinessHour.php is the master outlet-list endpoint.

## Configure .env
Use the verified request URL and parameters. Example shape only:
```dotenv
KFC_API_URL=https://example.invalid/api/outlets
KFC_API_METHOD=GET
KFC_API_PARAMS={"city":"Ahmedabad"}
KFC_API_HEADERS={}
KFC_API_BODY=
```
The example URL is deliberately non-functional. Replace it with the actual locator endpoint. The script searches JSON responses recursively for common ID fields (outlet_id, store_id, restaurant_id) and common name/address/city fields. For HTML/text responses it extracts outlet_id values only; names and addresses may need response-specific mapping.

## Run
```bash
python main.py
```
Creates kfc_india_restaurants.csv, deduplicated by outlet ID. If the endpoint is city- or map-viewport-based, query all required regions and merge results before treating the count as nationwide.

## Responsible use
Respect KFC's website terms, applicable law and rate limits. Use only data available through the public locator. Never publish cookies, authorization tokens or personal session data.
