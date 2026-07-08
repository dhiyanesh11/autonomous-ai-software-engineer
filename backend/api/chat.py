from fastapi import APIRouter

from agents.chat_agent import ChatAgent
from models.schemas import ChatRequest, ChatResponse

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    reply = ChatAgent.run(request.message)

    return ChatResponse(response=reply)