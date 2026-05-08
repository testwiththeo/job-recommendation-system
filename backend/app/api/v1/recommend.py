from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import TokenPayload, get_current_user
from app.schemas.recommend import RecommendRequest, RecommendResponse
from app.services.recommendation_service import RecommendationService

router = APIRouter(prefix="/recommend", tags=["Recommendations"])


@router.post(
    "",
    response_model=RecommendResponse,
    summary="Get top-N job recommendations based on user skill profile",
)
async def get_recommendations(
    payload: RecommendRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user),
):
    service = RecommendationService(db)
    try:
        result = await service.get_recommendations(
            user_id=current_user.user_id,
            skills_override=payload.skills_override,
            top_n=payload.top_n,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    return result
