from typing import Any
import httpx


class MCPClientError(RuntimeError):
    pass


class MCPHttpClient:
    """Small HTTP client for independent MCP-style campus servers.

    Each source server exposes:
    - GET /tools
    - POST /call {"tool_name": "...", "arguments": {...}}

    This keeps every campus data source independently deployable while the
    backend gateway has one common way to call them.
    """

    def __init__(self, base_url: str, source_name: str):
        self.base_url = base_url.rstrip("/")
        self.source_name = source_name

    async def call(self, tool_name: str, arguments: dict[str, Any] | None = None) -> Any:
        payload = {"tool_name": tool_name, "arguments": arguments or {}}
        try:
            async with httpx.AsyncClient(timeout=12.0) as client:
                response = await client.post(f"{self.base_url}/call", json=payload)
                response.raise_for_status()
                body = response.json()
        except Exception as exc:
            raise MCPClientError(f"{self.source_name} server call failed: {exc}") from exc

        if not body.get("ok", False):
            raise MCPClientError(body.get("error", f"{self.source_name} server returned an error"))
        return body.get("result")

    async def tools(self) -> list[dict[str, Any]]:
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                response = await client.get(f"{self.base_url}/tools")
                response.raise_for_status()
                return response.json().get("tools", [])
        except Exception:
            return []
