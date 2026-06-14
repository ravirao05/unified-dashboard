from pathlib import Path
from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel

DATA_PATH = Path(__file__).parent / "data" / "handbook.txt"

app = FastAPI(title="Academics MCP Server", version="1.0.0")


class ToolCall(BaseModel):
    tool_name: str
    arguments: dict[str, Any] = {}


def load_sections() -> list[dict[str, str]]:
    text = DATA_PATH.read_text(encoding="utf-8")
    sections: list[dict[str, str]] = []
    current_title = "General"
    current_lines: list[str] = []

    for line in text.splitlines():
        if line.startswith("## "):
            if current_lines:
                sections.append({"title": current_title, "content": " ".join(current_lines).strip()})
            current_title = line.replace("## ", "").strip()
            current_lines = []
        elif line.strip():
            current_lines.append(line.strip())

    if current_lines:
        sections.append({"title": current_title, "content": " ".join(current_lines).strip()})
    return sections


def search_academic_policy(query: str) -> list[dict[str, str]]:
    words = [word for word in query.lower().replace("?", " ").split() if len(word) > 2]
    scored: list[tuple[int, dict[str, str]]] = []
    for section in load_sections():
        searchable = f"{section['title']} {section['content']}".lower()
        score = sum(1 for word in words if word in searchable)
        if score > 0:
            scored.append((score, section))
    return [section for score, section in sorted(scored, key=lambda item: item[0], reverse=True)][:5]


def get_attendance_rules() -> list[dict[str, str]]:
    return search_academic_policy("attendance")


def get_exam_rules() -> list[dict[str, str]]:
    return search_academic_policy("examination exam")


def summary() -> dict[str, Any]:
    sections = load_sections()
    return {
        "documents_indexed": 1,
        "policy_sections": len(sections),
        "available_topics": [section["title"] for section in sections],
    }


@app.get("/health")
def health():
    return {"status": "ok", "server": "academics"}


@app.get("/tools")
def tools():
    return {
        "tools": [
            {"name": "search_academic_policy", "description": "Search academic handbook and policy text."},
            {"name": "get_attendance_rules", "description": "Return attendance policy."},
            {"name": "get_exam_rules", "description": "Return examination rules."},
            {"name": "summary", "description": "Return academics summary metrics."},
        ]
    }


@app.post("/call")
def call_tool(call: ToolCall):
    try:
        if call.tool_name == "search_academic_policy":
            return {"ok": True, "result": search_academic_policy(call.arguments.get("query", ""))}
        if call.tool_name == "get_attendance_rules":
            return {"ok": True, "result": get_attendance_rules()}
        if call.tool_name == "get_exam_rules":
            return {"ok": True, "result": get_exam_rules()}
        if call.tool_name == "summary":
            return {"ok": True, "result": summary()}
        return {"ok": False, "error": f"Unknown tool: {call.tool_name}"}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
