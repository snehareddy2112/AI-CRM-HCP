import json
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from langchain_core.messages import ToolMessage

from app.agent.graph import agent

router = APIRouter(prefix="/chat", tags=["AI"])


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
    interaction: Optional[Dict[str, Any]] = None


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    try:
        result = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": request.message.strip(),
                    }
                ]
            }
        )

        messages = result.get("messages", [])
        if not messages:
            return ChatResponse(reply="No response generated.")

        last_message = messages[-1]
        reply_text = getattr(last_message, "content", "") or "Operation completed."

        # Scan messages for any interaction payload returned from log_interaction or edit_interaction
        updated_interaction = None
        for msg in reversed(messages):
            if isinstance(msg, ToolMessage):
                try:
                    parsed = json.loads(msg.content)
                    if isinstance(parsed, dict) and "interaction" in parsed:
                        updated_interaction = parsed["interaction"]
                        break
                except (json.JSONDecodeError, TypeError):
                    continue

        return ChatResponse(
            reply=str(reply_text),
            interaction=updated_interaction,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Agent execution error: {str(e)}",
        )