import logging
from typing import Annotated
from http import HTTPStatus
from fastapi import APIRouter, Depends, UploadFile

from app.schemas.user import UsersDetail
from app.services.import_data import ImportService
from app.api.dependencies import get_import_service
from app.api.dependencies import get_current_user

logger = logging.getLogger(__name__)

import_router = APIRouter(prefix="/import", tags=["import"])


@import_router.post(
    "/quizzes/company/{company_id}", status_code=HTTPStatus.CREATED, response_model=dict
)
async def import_quiz(
    file: UploadFile,
    company_id: int,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[ImportService, Depends(get_import_service)],
) -> dict:
    content = await file.read()
    return await service.import_quiz(current_user.id, company_id, content)
