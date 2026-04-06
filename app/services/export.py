import logging
import csv
import io
from starlette.responses import StreamingResponse, JSONResponse

from app.models.membership import Role
from app.core.exceptions import (
    PermissionDeniedError,
    MemberNotFoundError,
    RedisError,
)
from app.repository.membership import MembershipRepository
from app.repository.quiz import QuizRepository
from app.schemas.quiz_attempt import QuizAttemptResponse
from app.services.redis import RedisService

logger = logging.getLogger(__name__)


class ExportService:
    def __init__(
        self,
        repo: QuizRepository,
        membership_repo: MembershipRepository,
        redis_service: RedisService,
    ):
        self.repo = repo
        self.membership_repo = membership_repo
        self.redis_service = redis_service

    async def get_my_attempts(
        self, user_id: int, export_format: str = "json"
    ) -> JSONResponse | StreamingResponse:

        try:
            quiz_attempts = await self.redis_service.get_attempts_by_user(
                user_id=user_id
            )
            logger.info(f"Attempts retrieved")
        except RedisError as e:
            logger.error(f"Failed to retrieve quiz attempts: {e}", exc_info=True)
            raise

        return self._format_response(quiz_attempts, export_format)

    async def get_user_attempts(
        self, requester_id: int, user_id: int, company_id, export_format: str = "json"
    ) -> JSONResponse | StreamingResponse:
        await self._check_permissions(company_id=company_id, user_id=requester_id)

        try:
            quiz_attempts = await self.redis_service.get_attempts_by_user_and_company(
                user_id=user_id, company_id=company_id
            )
            logger.info(f"Attempts retrieved")
        except RedisError as e:
            logger.error(f"Failed to retrieve  quiz attempts: {e}", exc_info=True)
            raise

        return self._format_response(quiz_attempts, export_format)

    async def get_company_attempts(
        self, requester_id: int, company_id, export_format: str = "json"
    ) -> JSONResponse | StreamingResponse:
        await self._check_permissions(company_id=company_id, user_id=requester_id)

        try:
            quiz_attempts = await self.redis_service.get_attempts_by_company(
                company_id=company_id
            )
            logger.info(f"Attempts retrieved")
        except RedisError as e:
            logger.error(f"Failed to retrieve  quiz attempts: {e}", exc_info=True)
            raise

        return self._format_response(quiz_attempts, export_format)

    async def get_quiz_attempts(
        self,
        quiz_id: int,
        requester_id: int,
        company_id: int,
        export_format: str = "json",
    ) -> JSONResponse | StreamingResponse:
        await self._check_permissions(company_id=company_id, user_id=requester_id)

        try:
            quiz_attempts = await self.redis_service.get_attempts_by_quiz_and_company(
                quiz_id=quiz_id, company_id=company_id
            )
            logger.info(f"Attempts retrieved")
        except RedisError as e:
            logger.error(f"Failed to retrieve  quiz attempts: {e}", exc_info=True)
            raise

        return self._format_response(quiz_attempts, export_format)

    def _to_csv(self, attempts: list[QuizAttemptResponse]) -> str:
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(
            [
                "attempt_id",
                "quiz_id",
                "user_id",
                "company_id",
                "took_at",
                "score",
                "question_id",
                "answer_id",
                "correct",
            ]
        )
        for attempt in attempts:
            for answer in attempt.answers:
                writer.writerow(
                    [
                        attempt.id,
                        attempt.quiz_id,
                        attempt.user_id,
                        attempt.company_id,
                        attempt.took_at,
                        attempt.score,
                        answer.question_id,
                        answer.answer_id,
                        answer.correct,
                    ]
                )
        return output.getvalue()

    async def _check_permissions(self, company_id: int, user_id: int):
        member = await self.membership_repo.get_by_ids(user_id, company_id)
        if not member:
            raise MemberNotFoundError(user_id)
        if member.role not in (Role.ADMIN, Role.OWNER):
            raise PermissionDeniedError()

    def _format_response(
        self, attempts: list[QuizAttemptResponse], export_format: str
    ) -> JSONResponse | StreamingResponse:
        if export_format == "json":
            return JSONResponse([a.model_dump(mode="json") for a in attempts])
        elif export_format == "csv":
            return StreamingResponse(
                iter([self._to_csv(attempts)]),
                media_type="text/csv",
                headers={"Content-Disposition": "attachment; filename=attempts.csv"},
            )
