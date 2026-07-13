from fastapi import APIRouter

from agents.manager_agent import ManagerAgent
from models.schemas import ChatRequest, ChatResponse

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    reply = ManagerAgent.run(request.message)

    return ChatResponse(response=reply)