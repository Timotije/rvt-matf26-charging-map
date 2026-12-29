from boto3.dynamodb.conditions import Key

from functions.db import table
from functions.responses import json_response
from functions.towns import normalize_town


def handler(event, context):
    town = normalize_town((event.get("queryStringParameters") or {}).get("town"))
    if town:
        result = table.query(IndexName="TownIndex", KeyConditionExpression=Key("town").eq(town))
        print(f"Town: {town} Count: {result['Count']} ScannedCount: {result['ScannedCount']}")
        return json_response(200, {"town": town, "count": result["Count"], "chargers": result["Items"]})

    result = table.scan()
    print(f"Scan (cela Srbija) Count: {result['Count']} ScannedCount: {result['ScannedCount']}")
    return json_response(200, {"town": None, "count": result["Count"], "chargers": result["Items"]})