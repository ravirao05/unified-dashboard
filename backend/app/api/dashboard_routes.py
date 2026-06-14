from fastapi import APIRouter, Depends

from app.ai.router import CampusAssistant
from app.auth.dependencies import get_current_user
from app.config import Settings, get_settings

router = APIRouter(tags=["dashboard"])


def get_assistant(settings: Settings = Depends(get_settings)) -> CampusAssistant:
    return CampusAssistant(settings)


@router.get("/dashboard/summary")
async def dashboard_summary(
    assistant: CampusAssistant = Depends(get_assistant),
    current_user: dict = Depends(get_current_user),
):
    return await assistant.dashboard_summary()
