




"""
Chat routes for RAG chatbot
"""
import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.schemas import ChatRequest, ChatResponse
from app.services import llm_service

router = APIRouter(prefix="/api", tags=["chat"])

        
@router.post("/chat", response_class=StreamingResponse)
async def chat_stream(request: ChatRequest):
    """
    Stream chat response
    
    Accepts user message and streams response in NDJSON format
    """
    try:
        async def generate():
            """Generate streaming response"""
            async for chunk in llm_service.stream_chat(request.message):
                # Send chunk as NDJSON
                json_chunk = json.dumps({"type": "text", "content": chunk})
                yield json_chunk + "\n"

            # Signal end of stream
            yield json.dumps({"type": "end"}) + "\n"

        return StreamingResponse(
            generate(),
            media_type="application/x-ndjson",
            headers={
                "Cache-Control": "no-cache",
                "X-Accel-Buffering": "no",
            }
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/chat/health")
async def health_check():
    """
    Health check endpoint for chat service
    """
    return {
        "status": "ok",
        "service": "chat",
        "llm_provider": llm_service.provider,
        "message": f"Chat service is healthy, using {llm_service.provider} provider"
    }
