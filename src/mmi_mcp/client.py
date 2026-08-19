import logging
from typing import Any, Optional
import httpx
from mmi_mcp.auth import auth_manager, MapplsAuthManager

logger = logging.getLogger("mmi_mcp.client")

class MapplsAPIClient:
    """
    Async HTTP client for interacting with MapmyIndia (Mappls) REST APIs.
    Automatically handles authentication headers, request formatting, and response parsing.
    """

    def __init__(self, auth: Optional[MapplsAuthManager] = None):
        self.auth = auth or auth_manager
        self.timeout = 20.0

    async def get(
        self,
        url: str,
        params: Optional[dict[str, Any]] = None,
        headers: Optional[dict[str, str]] = None
    ) -> dict[str, Any]:
        """Performs authenticated GET request to Mappls API."""
        if not self.auth.is_configured:
            logger.info("Operating in Mock Mode for URL: %s", url)
            return {"mock_response": True, "requested_url": url, "params": params or {}}

        auth_header = await self.auth.get_auth_header()
        request_headers = {**auth_header, **(headers or {})}

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.get(url, params=params, headers=request_headers)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPStatusError as exc:
                logger.error("API error (%d) at %s: %s", exc.response.status_code, url, exc.response.text)
                return {
                    "error": True,
                    "status_code": exc.response.status_code,
                    "message": exc.response.text
                }
            except Exception as exc:
                logger.error("Network request error at %s: %s", url, str(exc))
                return {
                    "error": True,
                    "message": f"Network request failed: {str(exc)}"
                }

    async def post(
        self,
        url: str,
        data: Optional[dict[str, Any]] = None,
        json_data: Optional[dict[str, Any]] = None,
        headers: Optional[dict[str, str]] = None
    ) -> dict[str, Any]:
        """Performs authenticated POST request to Mappls API."""
        if not self.auth.is_configured:
            logger.info("Operating in Mock Mode for URL: %s", url)
            return {"mock_response": True, "requested_url": url, "data": data or json_data}

        auth_header = await self.auth.get_auth_header()
        request_headers = {**auth_header, **(headers or {})}

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(url, data=data, json=json_data, headers=request_headers)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPStatusError as exc:
                logger.error("API error (%d) at %s: %s", exc.response.status_code, url, exc.response.text)
                return {
                    "error": True,
                    "status_code": exc.response.status_code,
                    "message": exc.response.text
                }
            except Exception as exc:
                logger.error("Network request error at %s: %s", url, str(exc))
                return {
                    "error": True,
                    "message": f"Network request failed: {str(exc)}"
                }

# Global default API client instance
api_client = MapplsAPIClient()
