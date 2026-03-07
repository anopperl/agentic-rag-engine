# app/services/planner.py

from __future__ import annotations
from typing import Dict, Any

from app.services.llm import get_llm_client
from app.core.config import Settings


PLANNER_SYSTEM_PROMPT = """
You are an AI planner for an agent system.

You must decide which route should handle the user request.

Available routes:

tool → if the user asks for DNA tools like GC content, reverse complement, HGVS parsing.

memory → if the user asks questions about stored documents or scientific knowledge.

chat → if the user is just chatting.

Return JSON only in this format:

{
 "route": "tool | memory | chat"
}
"""


def plan_route(message: str, settings: Settings) -> str:

    client = get_llm_client(settings)

    resp = client.chat.completions.create(
        model=settings.model,
        messages=[
            {"role": "system", "content": PLANNER_SYSTEM_PROMPT},
            {"role": "user", "content": message},
        ],
        temperature=0,
    )

    text = resp.choices[0].message.content

    if "tool" in text:
        return "tool"

    if "memory" in text:
        return "memory"

    return "chat"