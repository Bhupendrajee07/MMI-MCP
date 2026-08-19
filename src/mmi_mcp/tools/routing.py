import logging
from typing import Optional, Any
from mmi_mcp.client import api_client

logger = logging.getLogger("mmi_mcp.tools.routing")

ROUTE_BASE_URL = "https://apis.mappls.com/advancedmaps/v1"

async def mappls_get_directions(
    origin: str,
    destination: str,
    profile: str = "driving",
    resource: str = "route_adv",
    waypoints: Optional[str] = None
) -> dict[str, Any]:
    """
    Get driving, walking, biking, or trucking navigation directions between origin and destination coordinates/eLocs in India.

    Args:
        origin: Start location as "longitude,latitude" or eLoc (e.g. "77.2090,28.6139" or "DEL110").
        destination: End location as "longitude,latitude" or eLoc (e.g. "77.3725,28.6273" or "MMI123").
        profile: Transport profile mode: "driving", "biking", "walking", or "trucking". Default is "driving".
        resource: Route resource type: "route_adv", "route_eta", or "route". Default is "route_adv".
        waypoints: Optional semicolon-separated intermediate coordinates or eLocs (e.g. "77.25,28.62;77.30,28.63").

    Returns:
        Dictionary containing route distance (meters), duration (seconds), geometry, traffic delay, turn-by-turn instructions, and toll info.
    """
    token = await api_client.auth.get_access_token()
    coords = f"{origin};{waypoints};{destination}" if waypoints else f"{origin};{destination}"
    url = f"{ROUTE_BASE_URL}/{token}/{resource}/{profile}/{coords}"
    params = {
        "steps": "true",
        "geometries": "polyline",
        "overview": "full"
    }

    res = await api_client.get(url, params=params)

    if res.get("mock_response"):
        return {
            "status": "success",
            "mode": "mock",
            "origin": origin,
            "destination": destination,
            "profile": profile,
            "routes": [
                {
                    "distance": 18450,  # 18.45 km
                    "duration": 1620,   # 27 mins
                    "weight_name": "routability",
                    "weight": 1620,
                    "legs": [
                        {
                            "distance": 18450,
                            "duration": 1620,
                            "summary": "NH 48 / Outer Ring Rd",
                            "steps": [
                                {"instruction": "Head east on Main St", "distance": 500, "duration": 60},
                                {"instruction": "Merge onto NH 48", "distance": 15000, "duration": 1200},
                                {"instruction": "Take exit towards Destination", "distance": 2950, "duration": 360}
                            ]
                        }
                    ]
                }
            ]
        }
    return res

async def mappls_distance_matrix(
    origins: list[str],
    destinations: list[str],
    profile: str = "driving"
) -> dict[str, Any]:
    """
    Calculate travel distances and durations matrix between multiple origin and destination points in India.

    Args:
        origins: List of origin coordinate strings ["lng1,lat1", "lng2,lat2"] or eLocs.
        destinations: List of destination coordinate strings ["lng1,lat1", "lng2,lat2"] or eLocs.
        profile: Transport profile mode: "driving", "biking", "walking", or "trucking". Default is "driving".

    Returns:
        Dictionary containing distance matrix (meters) and duration matrix (seconds) between all origin-destination pairs.
    """
    token = await api_client.auth.get_access_token()
    origins_str = ";".join(origins)
    destinations_str = ";".join(destinations)
    all_points = f"{origins_str};{destinations_str}"
    
    # Generate origin/destination index parameters
    origin_indices = ";".join(str(i) for i in range(len(origins)))
    dest_indices = ";".join(str(i + len(origins)) for i in range(len(destinations)))

    url = f"{ROUTE_BASE_URL}/{token}/distance_matrix/{profile}/{all_points}"
    params = {
        "sources": origin_indices,
        "destinations": dest_indices
    }

    res = await api_client.get(url, params=params)

    if res.get("mock_response"):
        matrix_durations = []
        matrix_distances = []
        for i in range(len(origins)):
            dur_row = [1200 + (i + j) * 180 for j in range(len(destinations))]
            dist_row = [15000 + (i + j) * 2500 for j in range(len(destinations))]
            matrix_durations.append(dur_row)
            matrix_distances.append(dist_row)

        return {
            "status": "success",
            "mode": "mock",
            "origins_count": len(origins),
            "destinations_count": len(destinations),
            "profile": profile,
            "durations": matrix_durations,
            "distances": matrix_distances
        }
    return res

async def mappls_snap_to_road(
    coordinates: list[str],
    profile: str = "driving"
) -> dict[str, Any]:
    """
    Snap raw GPS coordinates trace to the nearest road network segments to smooth GPS noise.

    Args:
        coordinates: List of GPS coordinate strings ["lng1,lat1", "lng2,lat2", ...].
        profile: Transport mode profile ("driving", "biking", "trucking").

    Returns:
        Dictionary containing snapped map-matched road coordinates, confidence scores, and road names.
    """
    token = await api_client.auth.get_access_token()
    coords_str = ";".join(coordinates)
    url = f"{ROUTE_BASE_URL}/{token}/matching/{profile}/{coords_str}"

    res = await api_client.get(url)

    if res.get("mock_response"):
        return {
            "status": "success",
            "mode": "mock",
            "input_points_count": len(coordinates),
            "matchings": [
                {
                    "confidence": 0.95,
                    "legs": [],
                    "geometry": "snapped_polyline_mock_data"
                }
            ]
        }
    return res
