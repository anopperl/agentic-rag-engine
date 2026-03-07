from __future__ import annotations
from typing import Any, Dict
import logging

from app.services.agent_loop import run_agent
from app.services.vector_memory import search
from app.services.llm import get_llm_client
from app.core.config import Settings
from app.services.planner import plan_route

logger = logging.getLogger(__name__)

def _needs_tool_after_memory(message: str) -> bool:
    msg = message.lower()
    tool_keywords = [
        "gc content",
        "reverse complement",
        "hgvs",
        "dna sequence",
        "sequence",
        "atgc",
    ]
    return any(k in msg for k in tool_keywords)


async def run_brain(
    message: str,
    settings: Settings,
    db,
    top_k: int = 3,
    threshold: float = 0.7,
    source: str | None = None,
) -> Dict[str, Any]:
    """
    Brain routes request to:
    1) tool
    2) memory
    3) chat

    Multi-step addition:
    If route is memory and message also needs a tool,
    then do memory search first, then tool execution.
    """

    route = plan_route(message, settings)
    logger.info(f"Agent route decided: {route}")

    # 1) Tool route
    if route == "tool":
        logger.info("Executing TOOL route")
        reply = await run_agent(message, settings)
        return {
            "route": "tool",
            "reply": reply,
            "sources": [],
        }

    # 2) Memory route
    if route == "memory":
        logger.info("Executing MEMORY route")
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

            # memory + tool multi-step
            if _needs_tool_after_memory(message):
                logger.info("Executing MEMORY + TOOL multi-step flow")
                client = get_llm_client(settings)

                resp = client.chat.completions.create(
                    model=settings.model,
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "Use the provided CONTEXT to extract the exact biological text or sequence "
                                "needed to answer the user's request. "
                                "Return only a rewritten user request that includes the extracted sequence/info. "
                                "Do not explain anything."
                            ),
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
                    temperature=0,
                )

                rewritten_message = resp.choices[0].message.content or message

                tool_reply = await run_agent(rewritten_message, settings)

                return {
                    "route": "memory+tool",
                    "reply": tool_reply,
                    "sources": [
                        {
                            "id": h["id"],
                            "source": h.get("source"),
                            "distance": h["distance"],
                        }
                        for h in hits
                    ],
                }

            # normal memory answer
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

    # 3) Chat fallback
    client = get_llm_client(settings)
    logger.info("Executing CHAT fallback")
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