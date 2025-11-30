from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from app.routes import chat_router

app = FastAPI(
    title="RAG Chatbot API",
    description="RAG-powered chatbot with streaming responses",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(chat_router)


@app.get("/health")
async def health_check():
    """Global health check endpoint"""
    return {"status": "ok", "message": "RAG Chatbot API is running"}


uvicorn.run(app, host="0.0.0.0", port=8000)
