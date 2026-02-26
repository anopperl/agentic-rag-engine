from typing import Callable, Any, Dict

class ToolRegistry:
    def __init__(self) -> None:
        self._tools: Dict[str, dict] = {}

    def register(self, name: str, description: str, handler: Callable[..., Any]) -> None:
        self._tools[name] = {
            "name": name,
            "description": description,
            "handler": handler,
        }

    def list_tools(self):
        return [{"name": t["name"], "description": t["description"]} for t in self._tools.values()]

    def get(self, name: str):
        return self._tools.get(name)

registry = ToolRegistry()