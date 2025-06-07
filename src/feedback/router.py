from typing import List
from fastapi import APIRouter, Query, HTTPException
from src.database import SessionDep
from src.feedback.dao import FeedbackDAO
from src.feedback.schemas import SFeedback, SFeedbackCreate, SFeedbackFilter

router = APIRouter(prefix="/feedbacks", tags=["Обратная связь"])


@router.get("", summary="Получить все отчеты", response_model=List[SFeedback])
async def get_feedbacks(
    session: SessionDep, request_body: SFeedbackFilter = Query()
) -> List[SFeedback]:
    return await FeedbackDAO.find_all(
        session=session, **request_body.model_dump(exclude_none=True)
    )


@router.post("", summary="Создать отчет", response_model=SFeedback, status_code=201)
async def create_feedback(session: SessionDep, feedback: SFeedbackCreate) -> SFeedback:
    try:
        return await FeedbackDAO.add(session=session, **feedback.model_dump(exclude_none=True))
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Failed to create feedback: {str(e)}"
        )


@router.get("/{id}", summary="Получить отчет по ID", response_model=SFeedback)
async def get_feedback(session: SessionDep, id: int) -> SFeedback:
    feedback = await FeedbackDAO.find_one_or_none(session=session, id=id)
    if not feedback:
        raise HTTPException(status_code=404, detail=f"Feedback with id {id} not found")
    return feedback
