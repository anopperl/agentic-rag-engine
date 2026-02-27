from typing import Callable, Any, Dict, Optional, Type, List
from openai import BaseModel


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: Dict[str, dict] = {}

    def register(
        self,
        name: str,
        description: str,
        handler: Callable[..., Any],
        args_model: Optional[Type[BaseModel]] = None,
    ) -> None:
        self._tools[name] = {
            "name": name,
            "description": description,
            "handler": handler,
            "args_model": args_model,
        }

    def list_tools(self) -> List[dict]:
        """Safe metadata for LLM/UI."""
        out = []
        for t in self._tools.values():
            schema = None
            if t.get("args_model"):
                schema = t["args_model"].model_json_schema()
            out.append(
                {
                    "name": t["name"],
                    "description": t["description"],
                    "args_schema": schema,
                }
            )
        return out

    def get(self, name: str) -> Optional[dict]:
        return self._tools.get(name)


registry = ToolRegistry()
