import os
import time
import asyncio
import logging
from typing import Optional
import httpx
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("mmi_mcp.auth")

TOKEN_URL = "https://outpost.mappls.com/api/security/oauth/token"

class MapplsAuthManager:
    """
    Manages OAuth 2.0 Client Credentials token generation and caching for MapmyIndia (Mappls) APIs.
    Automatically refreshes access tokens before they expire.
    """

    def __init__(
        self,
        access_token: Optional[str] = None,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        refresh_buffer_seconds: int = 300
    ):
        self.static_token = access_token if access_token is not None else os.getenv("MAPPLS_ACCESS_TOKEN", "")
        self.client_id = client_id if client_id is not None else os.getenv("MAPPLS_CLIENT_ID", "")
        self.client_secret = client_secret if client_secret is not None else os.getenv("MAPPLS_CLIENT_SECRET", "")
        self.refresh_buffer_seconds = refresh_buffer_seconds

        self._access_token: Optional[str] = self.static_token if self.static_token else None
        self._token_type: str = "Bearer"
        self._expires_at: float = float("inf") if self.static_token else 0
        self._lock = asyncio.Lock()

    @property
    def is_configured(self) -> bool:
        """Checks if static token or Client ID/Secret credentials are configured."""
        return bool(self.static_token or (self.client_id and self.client_secret))

    def is_token_valid(self) -> bool:
        """Returns True if cached access token is still valid (accounting for refresh buffer)."""
        if self.static_token:
            return True
        if not self._access_token:
            return False
        return time.time() < (self._expires_at - self.refresh_buffer_seconds)

    async def get_access_token(self) -> str:
        """
        Gets a valid access token. Returns static token if provided, uses cached token if valid,
        or fetches a new one via OAuth. Returns mock token if unconfigured.
        """
        if self.static_token:
            return self.static_token

        if not self.is_configured:
            logger.warning("MAPPLS_ACCESS_TOKEN or (MAPPLS_CLIENT_ID, MAPPLS_CLIENT_SECRET) missing. Using mock authentication.")
            return "mock_mappls_access_token_dev_mode"

        async with self._lock:
            if self.is_token_valid() and self._access_token:
                return self._access_token

            logger.info("Fetching new OAuth 2.0 access token from Mappls...")
            async with httpx.AsyncClient() as client:
                try:
                    response = await client.post(
                        TOKEN_URL,
                        data={
                            "grant_type": "client_credentials",
                            "client_id": self.client_id,
                            "client_secret": self.client_secret
                        },
                        headers={
                            "Content-Type": "application/x-www-form-urlencoded",
                            "Accept": "application/json"
                        },
                        timeout=15.0
                    )
                    response.raise_for_status()
                    data = response.json()

                    self._access_token = data.get("access_token")
                    self._token_type = data.get("token_type", "Bearer")
                    expires_in = int(data.get("expires_in", 86400))
                    self._expires_at = time.time() + expires_in

                    logger.info("Successfully acquired Mappls access token (valid for %d seconds).", expires_in)
                    return self._access_token
                except httpx.HTTPStatusError as exc:
                    logger.error("HTTP authentication failed (%d): %s", exc.response.status_code, exc.response.text)
                    raise RuntimeError(f"Mappls authentication failed: {exc.response.status_code} - {exc.response.text}") from exc
                except Exception as exc:
                    logger.error("Failed to connect to Mappls OAuth server: %s", str(exc))
                    raise RuntimeError(f"Mappls token request network error: {str(exc)}") from exc

    async def get_auth_header(self) -> dict[str, str]:
        """Returns Authorization header dict."""
        token = await self.get_access_token()
        return {"Authorization": f"{self._token_type} {token}"}


# Global default auth manager instance
auth_manager = MapplsAuthManager()
