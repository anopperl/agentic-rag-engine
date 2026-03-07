
from __future__ import annotations
import re
from typing import Any, Dict

from app.services.agent_loop import run_agent
from app.services.vector_memory import search
from app.services.llm import get_llm_client
from app.core.config import Settings
from app.services.planner import plan_route

def _looks_like_bio_tool_query(message: str) -> bool:
    msg = message.lower()

    tool_keywords = [
        "gc content",
        "reverse complement",
        "hgvs",
        "dna sequence",
        "sequence",
        "atgc",
    ]

    if any(k in msg for k in tool_keywords):
        return True

    # direct DNA sequence pattern
    if re.search(r"\b[ATGCatgc]{4,}\b", message):
        return True

    return False


def _looks_like_doc_question(message: str) -> bool:
    msg = message.lower()

    doc_keywords = [
        "what is",
        "kya hai",
        "kya karta hai",
        "role",
        "function",
        "explain",
        "summarize",
        "repair",
        "cancer",
        "brca1",
        "brca2",
    ]

    return any(k in msg for k in doc_keywords)


async def run_brain(
    message: str,
    settings: Settings,
    db,
    top_k: int = 3,
    threshold: float = 0.7,
    source: str | None = None,
) -> Dict[str, Any]:
    """
    Rule-based orchestrator:
    1) If query looks like bio tool request -> use agent_loop tool flow
    2) Else if it looks like doc/memory question -> use RAG flow
    3) Else -> fallback to normal chat
    """

    route = plan_route(message, settings)


    # 1) Tool route
    if route == "tool":
        reply = await run_agent(message, settings)
        return {
            "route": "tool",
            "reply": reply,
            "sources": [],
        }

    # 2) RAG / memory route
    if route == "memory":
        hits = search(
            db,
            message,
            top_k=top_k,
            threshold=threshold,
            source=source,
        )

        if hits:
            context_blocks = []
            for h in hits:
                context_blocks.append(
                    f"[source={h.get('source')}, id={h['id']}, dist={h['distance']:.4f}]\n{h['text']}"
                )

            context = "\n\n---\n\n".join(context_blocks)

            client = get_llm_client(settings)
            resp = client.chat.completions.create(
                model=settings.model,
                messages=[
                    {
                        "role": "system",
                        "content": "Answer ONLY using the provided CONTEXT. If not present, say you don't know.",
                    },
                    {
                        "role": "system",
                        "content": f"CONTEXT:\n{context}",
                    },
                    {
                        "role": "user",
                        "content": message,
                    },
                ],
                temperature=0.2,
            )

            return {
                "route": "memory",
                "reply": resp.choices[0].message.content or "",
                "sources": [
                    {
                        "id": h["id"],
                        "source": h.get("source"),
                        "distance": h["distance"],
                    }
                    for h in hits
                ],
            }

    # 3) Normal chat fallback
    client = get_llm_client(settings)
    resp = client.chat.completions.create(
        model=settings.model,
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": message},
        ],
        temperature=0.2,
    )

    return {
        "route": "chat",
        "reply": resp.choices[0].message.content or "",
        "sources": [],
    }