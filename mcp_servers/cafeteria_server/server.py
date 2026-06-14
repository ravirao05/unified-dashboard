import csv
from datetime import date
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel

DATA_PATH = Path(__file__).parent / "data" / "menu.csv"

app = FastAPI(title="Cafeteria MCP Server", version="1.0.0")


class ToolCall(BaseModel):
    tool_name: str
    arguments: dict[str, Any] = {}


def load_menu() -> list[dict[str, str]]:
    with open(DATA_PATH, "r", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def get_menu_by_date(menu_date: str) -> dict[str, str] | None:
    for row in load_menu():
        if row["date"] == menu_date:
            return row
    return None


def get_today_menu() -> dict[str, str] | None:
    return get_menu_by_date(date.today().isoformat())


def search_food_item(item_name: str) -> list[dict[str, str]]:
    item = item_name.lower()
    matches = []
    for row in load_menu():
        content = " ".join([row["breakfast"], row["lunch"], row["dinner"]]).lower()
        if item in content:
            matches.append(row)
    return matches


def summary() -> dict[str, Any]:
    rows = load_menu()
    today = get_today_menu()
    return {
        "days_available": len(rows),
        "today_lunch": today.get("lunch") if today else "No menu uploaded for today",
        "today_dinner": today.get("dinner") if today else "No menu uploaded for today",
    }


@app.get("/health")
def health():
    return {"status": "ok", "server": "cafeteria"}


@app.get("/tools")
def tools():
    return {
        "tools": [
            {"name": "get_today_menu", "description": "Get today's breakfast, lunch, and dinner."},
            {"name": "get_menu_by_date", "description": "Get cafeteria menu for a YYYY-MM-DD date."},
            {"name": "search_food_item", "description": "Search dates where a food item is available."},
            {"name": "summary", "description": "Return cafeteria summary metrics."},
        ]
    }


@app.post("/call")
def call_tool(call: ToolCall):
    try:
        if call.tool_name == "get_today_menu":
            return {"ok": True, "result": get_today_menu()}
        if call.tool_name == "get_menu_by_date":
            return {"ok": True, "result": get_menu_by_date(call.arguments.get("date", ""))}
        if call.tool_name == "search_food_item":
            return {"ok": True, "result": search_food_item(call.arguments.get("item_name", ""))}
        if call.tool_name == "summary":
            return {"ok": True, "result": summary()}
        return {"ok": False, "error": f"Unknown tool: {call.tool_name}"}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
