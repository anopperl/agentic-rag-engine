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

    a, b = t.find("{"), t.rfind("}")
    if a == -1 or b == -1 or b <= a:
        return None

    try:
        return json.loads(t[a: b + 1])
    except Exception:
        return None


def _decision_prompt(user_msg: str) -> str:
    # now includes args schema
    tools = registry.list_tools()

    return f"""
You are a tool-using agent.

You MUST choose a tool ONLY from the list below, and follow its args_schema.
Return ONLY valid JSON (no extra text).
Schema:
{{"tool": "tool_name_or_null", "args": {{...}}}}

Tools:
{json.dumps(tools, ensure_ascii=False)}

Rules:
- If user asks GC content for a DNA sequence => tool="gc_content"
- If user asks reverse complement => tool="reverse_complement"
- If user asks to parse HGVS => tool="parse_hgvs"
- If no tool is needed => tool=null

User message: {user_msg}
""".strip()


async def run_agent(message: str, settings: Settings) -> str:
    client = get_llm_client(settings)

    # 1) LLM decides tool + args
    dec = client.chat.completions.create(
        model=settings.model,  # ✅ your Settings uses `model`
        messages=[{"role": "system", "content": _decision_prompt(message)}],
        temperature=0,
    )

    decision_text = dec.choices[0].message.content or ""
    decision = _extract_json(decision_text)

    # If decision invalid -> normal chat
    if not decision or "tool" not in decision:
        normal = client.chat.completions.create(
            model=settings.model,
            messages=[{"role": "user", "content": message}],
            temperature=0.2,
        )
        return normal.choices[0].message.content or ""

    tool_name = decision.get("tool")
    raw_args: Dict[str, Any] = decision.get("args") or {}

    # No tool -> normal chat
    if tool_name is None:
        normal = client.chat.completions.create(
            model=settings.model,
            messages=[{"role": "user", "content": message}],
            temperature=0.2,
        )
        return normal.choices[0].message.content or ""

    # Validate tool exists
    tool = registry.get(tool_name)
    if not tool:
        return f"Tool not found: {tool_name}"

    # 2) Validate args using Pydantic schema (MVP-4 core)
    args_model = tool.get("args_model")
    try:
        if args_model:
            validated = args_model(**raw_args)
            args = validated.model_dump()
        else:
            args = raw_args
    except Exception as e:
        return f"Bad tool args for {tool_name}: {e}"

    # 3) Execute tool
    try:
        result = tool["handler"](**args)
    except Exception as e:
        return f"Tool error ({tool_name}): {e}"

    # 4) Deterministic final reply (no LLM math)
    if tool_name == "gc_content":
        return f"{args.get('seq', '')} ka GC content {result}% hai."
    if tool_name == "reverse_complement":
        return f"{args.get('seq', '')} ka reverse complement: {result}"
    if tool_name == "parse_hgvs":
        return f"HGVS parsed: {result}"

    return f"Result: {result}"
