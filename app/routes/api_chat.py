from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from app.schema import ChatRequest
from app.services import LLMService

router = APIRouter()
llm_service = LLMService()


@router.post("/chat")
async def chat(data: ChatRequest):
    print(data.prompt)
    try:
        response = await llm_service.chat_with_ollama(data.prompt)
        return {"response": response}
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"An unexpected error occurred: {e}"
        )


@router.post("/chat/stream")
async def chat_with_olama(data: ChatRequest):
    return StreamingResponse(
        llm_service.chat_with_ollama_stream(data.prompt), media_type="text/event-stream"
    )
