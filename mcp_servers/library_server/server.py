import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel

DATA_PATH = Path(__file__).parent / "data" / "books.json"

app = FastAPI(title="Library MCP Server", version="1.0.0")


class ToolCall(BaseModel):
    tool_name: str
    arguments: dict[str, Any] = {}


def load_books() -> list[dict[str, Any]]:
    with open(DATA_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def text_score(book: dict[str, Any], query: str) -> int:
    searchable = " ".join(str(book.get(field, "")) for field in ["title", "author", "category", "location"]).lower()
    words = [word for word in query.lower().replace(":", " ").replace("?", " ").split() if len(word) > 2]
    return sum(1 for word in words if word in searchable)


def search_books(query: str) -> list[dict[str, Any]]:
    books = load_books()
    ranked = [(text_score(book, query), book) for book in books]
    matches = [book for score, book in sorted(ranked, key=lambda item: item[0], reverse=True) if score > 0]
    return matches[:5]


def check_availability(book_name: str) -> dict[str, Any] | None:
    matches = search_books(book_name)
    return matches[0] if matches else None


def summary() -> dict[str, Any]:
    books = load_books()
    return {
        "total_books": len(books),
        "available_titles": sum(1 for book in books if int(book["available_copies"]) > 0),
        "total_available_copies": sum(int(book["available_copies"]) for book in books),
    }


@app.get("/health")
def health():
    return {"status": "ok", "server": "library"}


@app.get("/tools")
def tools():
    return {
        "tools": [
            {"name": "search_books", "description": "Search books by title, author, category, or shelf."},
            {"name": "check_availability", "description": "Check availability for one book."},
            {"name": "summary", "description": "Return library summary metrics."},
        ]
    }


@app.post("/call")
def call_tool(call: ToolCall):
    try:
        if call.tool_name == "search_books":
            return {"ok": True, "result": search_books(call.arguments.get("query", ""))}
        if call.tool_name == "check_availability":
            return {"ok": True, "result": check_availability(call.arguments.get("book_name", ""))}
        if call.tool_name == "summary":
            return {"ok": True, "result": summary()}
        return {"ok": False, "error": f"Unknown tool: {call.tool_name}"}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
