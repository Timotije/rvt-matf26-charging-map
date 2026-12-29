import json
import os
import urllib.parse
import urllib.request
from decimal import Decimal

from functions.db import table
from functions.responses import json_response
from functions.towns import town_from_address

OCM_URL = "https://api.openchargemap.io/v3/poi"


def fetch_chargers():
    """Downloads every charger in Serbia from Open Charge Map, as a list of dicts."""
    params = {
        "key": os.environ["OCM_API_KEY"],
        "countrycode": "RS",
        "maxresults": 500,
        "compact": "true",
        "verbose": "false",
    }
    url = f"{OCM_URL}?{urllib.parse.urlencode(params)}"
    # OCM rejects Python's default User-Agent with 403
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "rvt-matf26-charging-map-matf/1.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def _decimal(value):
    return Decimal(str(value))


def to_item(charger):
    address = charger.get("AddressInfo") or {}
    town = town_from_address(address)
    latitude = address.get("Latitude")
    longitude = address.get("Longitude")
    if not town or latitude is None or longitude is None:
        return None

    item = {
        "chargerId": str(charger["ID"]),
        "town": town,
        "latitude": _decimal(latitude),
        "longitude": _decimal(longitude),
    }
    if address.get("Title"):
        item["title"] = address["Title"]
    if address.get("AddressLine1"):
        item["addressLine1"] = address["AddressLine1"]
    if address.get("Town") and str(address["Town"]).strip():
        item["townRaw"] = str(address["Town"]).strip()
    if address.get("Postcode"):
        item["postcode"] = str(address["Postcode"])
    if charger.get("NumberOfPoints") is not None:
        item["numberOfPoints"] = _decimal(charger["NumberOfPoints"])
    if charger.get("IsRecentlyVerified") is not None:
        item["isRecentlyVerified"] = bool(charger["IsRecentlyVerified"])
    return item


def handler(event, context):
    chargers = fetch_chargers()
    items = [item for item in (to_item(charger) for charger in chargers) if item]
    with table.batch_writer() as batch:
        for item in items:
            batch.put_item(Item=item)
    print(f"Synced {len(items)} of {len(chargers)} chargers from Open Charge Map")
    return json_response(200, {"synced": len(items), "skipped": len(chargers) - len(items)})
