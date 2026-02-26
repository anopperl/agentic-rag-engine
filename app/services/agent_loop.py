# app/services/agent_loop.py

import json
from typing import Any, Dict, Optional

from app.core.config import Settings
from app.services.llm import get_llm_client
from app.tools.registry import registry


def _extract_json(text: str) -> Optional[dict]:
    """Extract and parse JSON from LLM output (handles ```json fences)."""
    if not text:
        return None

    t = text.strip()

    # Remove ```json ... ``` fences if present
    if t.startswith("```"):
        t = t.split("\n", 1)[-1]
        if "```" in t:
            t = t.rsplit("```", 1)[0].strip()

    # Grab first {...}
    a, b = t.find("{"), t.rfind("}")
    if a == -1 or b == -1 or b <= a:
        return None

    try:
        return json.loads(t[a : b + 1])
    except Exception:
        return None


def _decision_prompt(user_msg: str) -> str:
    allowed = [t["name"] for t in registry.list_tools()]

    return f"""
You are a tool-using agent.

Allowed tool names (MUST choose ONLY from this list): {allowed}

Return ONLY valid JSON (no extra text).
Schema:
{{"tool": "tool_name_or_null", "args": {{...}}}}

Rules:
- For GC content requests: tool="gc_content", args={{"seq":"DNA_SEQUENCE"}}
- For reverse complement requests: tool="reverse_complement", args={{"seq":"DNA_SEQUENCE"}}
- For HGVS parsing requests: tool="parse_hgvs", args={{"hgvs":"FULL_STRING"}}
- If no tool needed: tool=null

User message: {user_msg}
""".strip()


async def run_agent(message: str, settings: Settings) -> str:
    """
    Agent loop:
    1) LLM decides tool + args (strict JSON)
    2) Validate tool name
    3) Execute tool
    4) Return tool result directly (no hallucination)
    """

    client = get_llm_client(settings)

    # 1) Decide tool
    dec = client.chat.completions.create(
        model=settings.model,
        messages=[{"role": "system", "content": _decision_prompt(message)}],
        temperature=0,
    )

    decision_text = dec.choices[0].message.content or ""
    decision = _extract_json(decision_text)

    # If decision invalid -> fallback normal chat
    if not decision or "tool" not in decision:
        normal = client.chat.completions.create(
            model=settings.model,
            messages=[{"role": "user", "content": message}],
            temperature=0.2,
        )
        return normal.choices[0].message.content or ""

    tool_name = decision.get("tool")
    args: Dict[str, Any] = decision.get("args") or {}

    # If no tool -> normal chat
    if tool_name is None:
        normal = client.chat.completions.create(
            model=settings.model,
            messages=[{"role": "user", "content": message}],
            temperature=0.2,
        )
        return normal.choices[0].message.content or ""

    # Validate tool name
    allowed_names = {t["name"] for t in registry.list_tools()}
    if tool_name not in allowed_names:
        return f"Tool not allowed: {tool_name}. Allowed: {sorted(list(allowed_names))}"

    tool = registry.get(tool_name)
    if not tool:
        return f"Tool not found: {tool_name}"

    # 2) Execute tool
    try:
        result = tool["handler"](**args)
    except Exception as e:
        return f"Tool error: {e}"

    # 3) Return result directly (no LLM explanation)
    # Special formatting for known tools:
    if tool_name == "gc_content":
        seq = args.get("seq", "")
        return f"{seq} ka GC content {result}% hai."
    if tool_name == "reverse_complement":
        seq = args.get("seq", "")
        return f"{seq} ka reverse complement: {result}"
    if tool_name == "parse_hgvs":
        return f"HGVS parsed: {result}"

    return f"Result: {result}"