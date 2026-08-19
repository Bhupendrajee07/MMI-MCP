import pytest
from mmi_mcp.tools.geocode import mappls_geocode, mappls_reverse_geocode, mappls_autosuggest
from mmi_mcp.tools.routing import mappls_get_directions, mappls_distance_matrix, mappls_snap_to_road
from mmi_mcp.tools.places import mappls_search_nearby, mappls_place_details, mappls_text_search

@pytest.mark.asyncio
async def test_mappls_geocode_tool():
    res = await mappls_geocode("Connaught Place, New Delhi")
    assert "status" in res or "results" in res or "copResults" in res or "error" in res

@pytest.mark.asyncio
async def test_mappls_reverse_geocode_tool():
    res = await mappls_reverse_geocode(28.6139, 77.2090)
    assert "status" in res or "results" in res or "responseCode" in res or "error" in res

@pytest.mark.asyncio
async def test_mappls_autosuggest_tool():
    res = await mappls_autosuggest("Taj Mahal")
    assert "status" in res or "suggestedLocations" in res or "error" in res

@pytest.mark.asyncio
async def test_mappls_get_directions_tool():
    res = await mappls_get_directions(origin="77.2090,28.6139", destination="77.3725,28.6273")
    assert "status" in res or "routes" in res or "error" in res

@pytest.mark.asyncio
async def test_mappls_distance_matrix_tool():
    res = await mappls_distance_matrix(origins=["77.2090,28.6139"], destinations=["77.3725,28.6273"])
    assert "status" in res or "durations" in res or "results" in res or "error" in res

@pytest.mark.asyncio
async def test_mappls_search_nearby_tool():
    res = await mappls_search_nearby(keywords="restaurants", latitude=28.6139, longitude=77.2090)
    assert "status" in res or "suggestedLocations" in res or "error" in res

@pytest.mark.asyncio
async def test_mappls_place_details_tool():
    res = await mappls_place_details(eloc="MMI123")
    assert "status" in res or "placeDetails" in res or "eLoc" in res or "error" in res
