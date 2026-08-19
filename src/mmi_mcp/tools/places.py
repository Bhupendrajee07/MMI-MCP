import logging
from typing import Optional, Any
from mmi_mcp.client import api_client

logger = logging.getLogger("mmi_mcp.tools.places")

NEARBY_BASE_URL = "https://atlas.mappls.com/api/places/nearby/json"
PLACE_DETAILS_BASE_URL = "https://explore.mappls.com/apis/O2O/entity"
TEXT_SEARCH_BASE_URL = "https://atlas.mappls.com/api/places/textsearch/json"

async def mappls_search_nearby(
    keywords: str,
    latitude: float,
    longitude: float,
    radius: int = 1000,
    page: Optional[int] = 1
) -> dict[str, Any]:
    """
    Search points of interest (POIs) such as restaurants, fuel stations, ATMs, EV chargers, hospitals, hotels near given coordinates.

    Args:
        keywords: Category or search terms (e.g. "restaurants", "EV charging station", "ATM", "hospital", "fuel pump").
        latitude: Center search latitude (e.g. 28.6139).
        longitude: Center search longitude (e.g. 77.2090).
        radius: Search radius in meters (100 to 10000, default 1000).
        page: Page number for paginated results (default 1).

    Returns:
        Dictionary containing list of nearby places with distance, eLoc, coordinates, address, and category.
    """
    params = {
        "keywords": keywords,
        "refLocation": f"{latitude},{longitude}",
        "radius": radius,
        "page": page
    }

    res = await api_client.get(NEARBY_BASE_URL, params=params)

    if res.get("mock_response"):
        return {
            "status": "success",
            "mode": "mock",
            "keywords": keywords,
            "center": {"lat": latitude, "lng": longitude},
            "radius": radius,
            "suggestedLocations": [
                {
                    "placeName": f"Popular {keywords.title()} Spot A",
                    "placeAddress": "12, Ring Road, Market Area",
                    "distance": 250,
                    "eLoc": "POI001",
                    "latitude": latitude + 0.002,
                    "longitude": longitude + 0.002,
                    "keywords": [keywords]
                },
                {
                    "placeName": f"Premium {keywords.title()} Hub B",
                    "placeAddress": "45, Central Avenue",
                    "distance": 680,
                    "eLoc": "POI002",
                    "latitude": latitude - 0.004,
                    "longitude": longitude + 0.003,
                    "keywords": [keywords]
                }
            ]
        }
    return res

async def mappls_place_details(eloc: str) -> dict[str, Any]:
    """
    Retrieve rich location attributes and details for a location using its 6-character Mappls eLoc code.

    Args:
        eloc: The 6-character alphanumeric Mappls eLoc identifier (e.g. "MMI123" or "DEL110").

    Returns:
        Dictionary containing complete place information including precise coordinates, address hierarchy, category, contact info, and pin code.
    """
    url = f"{PLACE_DETAILS_BASE_URL}/{eloc}"

    res = await api_client.get(url)

    if res.get("mock_response"):
        return {
            "status": "success",
            "mode": "mock",
            "eLoc": eloc,
            "placeDetails": {
                "eLoc": eloc,
                "placeName": f"Mappls Landmark ({eloc})",
                "address": "Plot 15, Tech Park, Block C",
                "city": "Bengaluru",
                "state": "Karnataka",
                "pincode": "560100",
                "latitude": 12.9716,
                "longitude": 77.5946,
                "type": "POI",
                "brand": "MapmyIndia",
                "verified": True
            }
        }
    return res

async def mappls_text_search(
    query: str,
    location: Optional[str] = None
) -> dict[str, Any]:
    """
    Perform smart text search across place entities with auto-correction for spelling variations.

    Args:
        query: Full text search string (e.g. "Coffee shops near Indiranagar Bangalore").
        location: Optional lat,lng string for location biasing (e.g. "12.9716,77.5946").

    Returns:
        Dictionary of matched places with eLoc codes, addresses, coordinates, and relevance scores.
    """
    params: dict[str, Any] = {"query": query}
    if location:
        params["location"] = location

    res = await api_client.get(TEXT_SEARCH_BASE_URL, params=params)

    if res.get("mock_response"):
        return {
            "status": "success",
            "mode": "mock",
            "query": query,
            "results": [
                {
                    "placeName": "Third Wave Coffee",
                    "placeAddress": "100 Feet Rd, Indiranagar, Bengaluru, Karnataka 560038",
                    "eLoc": "TXT001",
                    "latitude": 12.9783,
                    "longitude": 77.6408
                },
                {
                    "placeName": "Blue Tokai Coffee Roasters",
                    "placeAddress": "12th Main Rd, Indiranagar, Bengaluru, Karnataka 560038",
                    "eLoc": "TXT002",
                    "latitude": 12.9741,
                    "longitude": 77.6432
                }
            ]
        }
    return res
