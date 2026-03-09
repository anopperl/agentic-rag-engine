from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.tools.registry import registry

router = APIRouter()


class InvokeRequest(BaseModel):
    args: dict


@router.get("/tools")
def list_tools():
    return {"tools": registry.list_tools()}


@router.post("/tools/{name}/invoke")
def invoke_tool(name: str, req: InvokeRequest):
    tool = registry.get(name)
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")

    handler = tool["handler"]
    try:
        result = handler(**req.args)
        return {"tool": name, "result": result}
    except TypeError as e:
        raise HTTPException(status_code=400, detail=f"Bad args: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
