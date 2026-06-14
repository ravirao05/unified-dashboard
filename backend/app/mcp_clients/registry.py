from app.config import Settings
from app.mcp_clients.base_client import MCPHttpClient


def build_registry(settings: Settings) -> dict[str, MCPHttpClient]:
    return {
        "library": MCPHttpClient(settings.library_server_url, "library"),
        "cafeteria": MCPHttpClient(settings.cafeteria_server_url, "cafeteria"),
        "events": MCPHttpClient(settings.events_server_url, "events"),
        "academics": MCPHttpClient(settings.academics_server_url, "academics"),
    }
