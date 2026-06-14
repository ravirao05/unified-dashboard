from fastapi import APIRouter, Depends

from app.ai.router import CampusAssistant
from app.auth.dependencies import get_current_user
from app.config import Settings, get_settings
from app.schemas import ChatRequest, ChatResponse

router = APIRouter(tags=["chat"])


def get_assistant(settings: Settings = Depends(get_settings)) -> CampusAssistant:
    return CampusAssistant(settings)


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    assistant: CampusAssistant = Depends(get_assistant),
    current_user: dict = Depends(get_current_user),
):
    result = await assistant.answer(request.message)
    return ChatResponse(**result)
