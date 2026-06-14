import json
from datetime import date
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel

DATA_PATH = Path(__file__).parent / "data" / "events.json"

app = FastAPI(title="Events MCP Server", version="1.0.0")


class ToolCall(BaseModel):
    tool_name: str
    arguments: dict[str, Any] = {}


def load_events() -> list[dict[str, Any]]:
    with open(DATA_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def get_upcoming_events(limit: int = 5) -> list[dict[str, Any]]:
    today = date.today().isoformat()
    upcoming = [event for event in load_events() if event["date"] >= today]
    return sorted(upcoming, key=lambda event: (event["date"], event["time"]))[:limit]


def get_events_by_date(event_date: str) -> list[dict[str, Any]]:
    return [event for event in load_events() if event["date"] == event_date]


def search_events(query: str, event_date: str | None = None) -> list[dict[str, Any]]:
    if event_date:
        candidates = get_events_by_date(event_date)
    else:
        candidates = load_events()

    words = [word for word in query.lower().replace("?", " ").split() if len(word) > 2]
    results = []
    for event in candidates:
        searchable = " ".join(str(value) for value in event.values()).lower()
        if not words or any(word in searchable for word in words):
            results.append(event)
    return sorted(results, key=lambda event: (event["date"], event["time"]))[:5]


def summary() -> dict[str, Any]:
    events = load_events()
    upcoming = get_upcoming_events()
    return {
        "total_events": len(events),
        "upcoming_events": len(upcoming),
        "next_event": upcoming[0] if upcoming else None,
    }


@app.get("/health")
def health():
    return {"status": "ok", "server": "events"}


@app.get("/tools")
def tools():
    return {
        "tools": [
            {"name": "get_upcoming_events", "description": "Get upcoming campus events."},
            {"name": "get_events_by_date", "description": "Get events for a date."},
            {"name": "search_events", "description": "Search events by keyword and optional date."},
            {"name": "summary", "description": "Return events summary metrics."},
        ]
    }


@app.post("/call")
def call_tool(call: ToolCall):
    try:
        if call.tool_name == "get_upcoming_events":
            return {"ok": True, "result": get_upcoming_events(int(call.arguments.get("limit", 5)))}
        if call.tool_name == "get_events_by_date":
            return {"ok": True, "result": get_events_by_date(call.arguments.get("date", ""))}
        if call.tool_name == "search_events":
            return {"ok": True, "result": search_events(call.arguments.get("query", ""), call.arguments.get("date"))}
        if call.tool_name == "summary":
            return {"ok": True, "result": summary()}
        return {"ok": False, "error": f"Unknown tool: {call.tool_name}"}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
