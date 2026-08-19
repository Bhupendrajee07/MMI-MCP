import logging
from typing import Optional, Any
from mmi_mcp.client import api_client

logger = logging.getLogger("mmi_mcp.tools.geocode")

GEOCODE_BASE_URL = "https://atlas.mappls.com/api/places/geocode"
REV_GEOCODE_BASE_URL = "https://apis.mappls.com/advancedmaps/v1"
AUTOSUGGEST_BASE_URL = "https://atlas.mappls.com/api/places/search/json"

async def mappls_geocode(address: str, region: str = "IND") -> dict[str, Any]:
    """
    Geocode an address or location text to retrieve latitude, longitude, eLoc code, and standardized address details in India.

    Args:
        address: The target address, city, landmark, or location query string (e.g. "Connaught Place, New Delhi" or "Electronic City, Bengaluru").
        region: Country region filter (default: "IND" for India).

    Returns:
        Dictionary containing geocoded location candidates with coordinates (lat/lng), eLoc code, formatted address, and confidence scores.
    """
    params = {
        "address": address,
        "region": region
    }
    
    res = await api_client.get(GEOCODE_BASE_URL, params=params)
    
    if res.get("mock_response"):
        return {
            "status": "success",
            "mode": "mock",
            "query": address,
            "results": [
                {
                    "houseNumber": "12",
                    "houseName": "Mappls House",
                    "poi": address,
                    "street": "Main Road",
                    "subLocality": "Sector 62",
                    "locality": "Noida",
                    "city": "Noida",
                    "state": "Uttar Pradesh",
                    "pincode": "201301",
                    "latitude": 28.627392,
                    "longitude": 77.372501,
                    "eLoc": "MMI123",
                    "formattedAddress": f"{address}, Noida, Uttar Pradesh, 201301"
                }
            ]
        }
    return res

async def mappls_reverse_geocode(latitude: float, longitude: float) -> dict[str, Any]:
    """
    Reverse geocode a pair of geographic coordinates (latitude and longitude) to get the corresponding formatted address and administrative details.

    Args:
        latitude: The latitude coordinate (e.g. 28.6139).
        longitude: The longitude coordinate (e.g. 77.2090).

    Returns:
        Dictionary containing formatted address, street, locality, district, state, pincode, and nearest POI/eLoc.
    """
    url = f"{REV_GEOCODE_BASE_URL}/rev_geocode"
    params = {
        "lat": latitude,
        "lng": longitude
    }

    res = await api_client.get(url, params=params)

    if res.get("mock_response"):
        return {
            "status": "success",
            "mode": "mock",
            "latitude": latitude,
            "longitude": longitude,
            "results": [
                {
                    "houseNumber": "Building A",
                    "poi": "Connaught Place Circle",
                    "street": "Radial Road",
                    "subLocality": "Connaught Place",
                    "locality": "New Delhi",
                    "city": "New Delhi",
                    "district": "Central Delhi",
                    "state": "Delhi",
                    "pincode": "110001",
                    "eLoc": "DEL110",
                    "formattedAddress": f"Connaught Place, New Delhi, Delhi 110001 (Lat: {latitude}, Lng: {longitude})"
                }
            ]
        }
    return res

async def mappls_autosuggest(
    query: str,
    location: Optional[str] = None,
    zoom: Optional[int] = None
) -> dict[str, Any]:
    """
    Auto-suggest location search predictions for user input as text is typed. Returns ranked place recommendations.

    Args:
        query: The search query prefix (e.g. "Taj Mahal" or "Fortis Hosp").
        location: Optional lat,lng string center focus for proximity ranking (e.g. "28.6139,77.2090").
        zoom: Optional map zoom level (1 to 18) for search bounds context.

    Returns:
        Dictionary containing list of suggested locations, eLoc codes, place types, and distance from focus location.
    """
    params: dict[str, Any] = {"query": query}
    if location:
        params["location"] = location
    if zoom is not None:
        params["zoom"] = zoom

    res = await api_client.get(AUTOSUGGEST_BASE_URL, params=params)

    if res.get("mock_response"):
        return {
            "status": "success",
            "mode": "mock",
            "query": query,
            "suggestedLocations": [
                {
                    "placeName": f"{query} Main Branch",
                    "placeAddress": f"{query}, MG Road, City Center",
                    "eLoc": "SUG001",
                    "latitude": 28.6,
                    "longitude": 77.2,
                    "type": "POI"
                },
                {
                    "placeName": f"{query} North Extension",
                    "placeAddress": f"{query}, Outer Ring Road",
                    "eLoc": "SUG002",
                    "latitude": 28.65,
                    "longitude": 77.25,
                    "type": "LOCALITY"
                }
            ]
        }
    return res
