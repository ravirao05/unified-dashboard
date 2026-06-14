from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any

from groq import AsyncGroq

from app.ai.prompts import ANSWER_SYSTEM_PROMPT, ROUTER_SYSTEM_PROMPT
from app.config import Settings
from app.mcp_clients.base_client import MCPClientError
from app.mcp_clients.registry import build_registry

VALID_SOURCES = {"library", "cafeteria", "events", "academics"}


@dataclass
class RouteDecision:
    sources: list[str]
    date: str | None
    keywords: list[str]
    used_llm: bool


class CampusAssistant:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.clients = build_registry(settings)
        self.groq_client = AsyncGroq(api_key=settings.groq_api_key) if settings.groq_api_key else None

    async def answer(self, message: str) -> dict[str, Any]:
        route = await self._route(message)
        source_results = await self._call_sources(message, route)
        answer = await self._summarize(message, source_results, route.used_llm)
        return {
            "answer": answer,
            "sources": route.sources,
            "data": source_results,
            "used_llm": route.used_llm,
        }

    async def dashboard_summary(self) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for source, client in self.clients.items():
            try:
                result[source] = await client.call("summary", {})
            except MCPClientError as exc:
                result[source] = {"error": str(exc)}
        return result

    async def _route(self, message: str) -> RouteDecision:
        if self.groq_client:
            try:
                completion = await self.groq_client.chat.completions.create(
                    model=self.settings.groq_model,
                    messages=[
                        {"role": "system", "content": ROUTER_SYSTEM_PROMPT},
                        {"role": "user", "content": message},
                    ],
                    temperature=0,
                    response_format={"type": "json_object"},
                )
                raw = completion.choices[0].message.content or "{}"
                data = json.loads(raw)
                sources = [s for s in data.get("sources", []) if s in VALID_SOURCES]
                if sources:
                    return RouteDecision(
                        sources=sources,
                        date=self._normalize_date(data.get("date"), message),
                        keywords=data.get("keywords", []),
                        used_llm=True,
                    )
            except Exception:
                # Never break the demo because of an LLM/API issue.
                pass

        fallback = self._rule_based_route(message)
        fallback.used_llm = False
        return fallback

    def _rule_based_route(self, message: str) -> RouteDecision:
        text = message.lower()
        sources: list[str] = []

        if any(k in text for k in ["book", "library", "author", "shelf", "copies", "borrow", "available"]):
            sources.append("library")
        if any(k in text for k in ["food", "menu", "lunch", "breakfast", "dinner", "canteen", "cafeteria", "meal"]):
            sources.append("cafeteria")
        if any(k in text for k in ["event", "workshop", "seminar", "club", "fest", "competition", "hackathon"]):
            sources.append("events")
        if any(k in text for k in ["attendance", "exam", "policy", "rule", "handbook", "grade", "cgpa", "leave"]):
            sources.append("academics")

        if not sources:
            sources = ["library", "cafeteria", "events", "academics"]

        words = re.findall(r"[a-zA-Z0-9]+", message)
        keywords = [w for w in words if len(w) > 2][:8]
        return RouteDecision(
            sources=list(dict.fromkeys(sources)),
            date=self._normalize_date(None, message),
            keywords=keywords,
            used_llm=False,
        )

    def _normalize_date(self, llm_date: str | None, message: str) -> str | None:
        if llm_date and isinstance(llm_date, str):
            try:
                datetime.strptime(llm_date, "%Y-%m-%d")
                return llm_date
            except ValueError:
                pass

        text = message.lower()
        today = date.today()
        if "tomorrow" in text:
            return (today + timedelta(days=1)).isoformat()
        if "today" in text:
            return today.isoformat()

        match = re.search(r"(20\d{2}-\d{2}-\d{2})", message)
        if match:
            return match.group(1)
        return None

    async def _call_sources(self, message: str, route: RouteDecision) -> dict[str, Any]:
        results: dict[str, Any] = {}
        for source in route.sources:
            client = self.clients[source]
            try:
                if source == "library":
                    results[source] = await client.call("search_books", {"query": message})
                elif source == "cafeteria":
                    if route.date:
                        results[source] = await client.call("get_menu_by_date", {"date": route.date})
                    else:
                        results[source] = await client.call("get_today_menu", {})
                elif source == "events":
                    results[source] = await client.call("search_events", {"query": message, "date": route.date})
                elif source == "academics":
                    results[source] = await client.call("search_academic_policy", {"query": message})
            except MCPClientError as exc:
                results[source] = {"error": str(exc)}
        return results

    async def _summarize(self, message: str, source_results: dict[str, Any], used_llm: bool) -> str:
        if self.groq_client and used_llm:
            try:
                completion = await self.groq_client.chat.completions.create(
                    model=self.settings.groq_model,
                    messages=[
                        {"role": "system", "content": ANSWER_SYSTEM_PROMPT},
                        {
                            "role": "user",
                            "content": json.dumps(
                                {"user_question": message, "source_results": source_results},
                                ensure_ascii=False,
                            ),
                        },
                    ],
                    temperature=0.2,
                )
                return completion.choices[0].message.content or self._fallback_answer(source_results)
            except Exception:
                pass
        return self._fallback_answer(source_results)

    def _fallback_answer(self, source_results: dict[str, Any]) -> str:
        if not source_results:
            return "I could not find a matching campus source for this query."

        lines: list[str] = []
        for source, result in source_results.items():
            if isinstance(result, dict) and result.get("error"):
                lines.append(f"{source.title()}: {result['error']}")
                continue

            if source == "library":
                books = result if isinstance(result, list) else []
                if not books:
                    lines.append("Library: No matching books found.")
                else:
                    lines.append("Library: " + "; ".join(
                        f"{b['title']} by {b['author']} — {b['available_copies']} copies, {b['location']}"
                        for b in books[:3]
                    ))
            elif source == "cafeteria":
                if not result:
                    lines.append("Cafeteria: No menu found for that date.")
                else:
                    lines.append(
                        f"Cafeteria ({result.get('date')}): Breakfast: {result.get('breakfast')}, "
                        f"Lunch: {result.get('lunch')}, Dinner: {result.get('dinner')}"
                    )
            elif source == "events":
                events = result if isinstance(result, list) else []
                if not events:
                    lines.append("Events: No matching events found.")
                else:
                    lines.append("Events: " + "; ".join(
                        f"{e['title']} on {e['date']} at {e['time']} in {e['venue']}"
                        for e in events[:3]
                    ))
            elif source == "academics":
                policies = result if isinstance(result, list) else []
                if not policies:
                    lines.append("Academics: No matching policy found.")
                else:
                    lines.append("Academics: " + " ".join(
                        f"{p['title']}: {p['content']}"
                        for p in policies[:2]
                    ))

        return "\n".join(lines)
