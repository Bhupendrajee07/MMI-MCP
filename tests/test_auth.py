import pytest
from mmi_mcp.auth import MapplsAuthManager

@pytest.mark.asyncio
async def test_auth_manager_unconfigured():
    auth = MapplsAuthManager(access_token="", client_id="", client_secret="")
    assert auth.is_configured is False
    assert auth.is_token_valid() is False
    
    token = await auth.get_access_token()
    assert token == "mock_mappls_access_token_dev_mode"

@pytest.mark.asyncio
async def test_auth_header_format():
    auth = MapplsAuthManager(client_id="", client_secret="")
    header = await auth.get_auth_header()
    assert "Authorization" in header
    assert header["Authorization"].lower().startswith("bearer ")

@pytest.mark.asyncio
async def test_static_access_token():
    auth = MapplsAuthManager(access_token="custom_token_12345", client_id="", client_secret="")
    assert auth.is_configured is True
    assert auth.is_token_valid() is True
    token = await auth.get_access_token()
    assert token == "custom_token_12345"
