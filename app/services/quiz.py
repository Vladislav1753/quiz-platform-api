import logging
from collections import defaultdict
from datetime import timedelta, datetime

from redis.asyncio import Redis

from app.models.answer import Answer
from app.models.membership import Role, MembershipStatus
from app.models.question import Question
from app.models.quiz_attempt import QuizAttempt
from app.models.user_answer import UserAnswer
from app.repository.quiz_attempt import QuizAttemptRepository
from app.schemas.quiz_attempt import (
    QuizScoreSummary,
    UserScoreTrend,
    WeeklyScore,
    MemberLastAttempt,
    QuizScoreTrend,
)
from app.schemas.answer import Answer as AnswerSchema, UpdateAnswer, AnswerResponse
from app.schemas.question import CreateQuestion, UpdateQuestion, QuestionResponse
from app.schemas.quiz import CreateQuiz, UpdateQuiz, QuizResponse
from app.models.quiz import Quiz
from app.core.exceptions import (
    DBError,
    PermissionDeniedError,
    MemberNotFoundError,
    QuizNotFoundError,
    QuestionNotFoundError,
    AnswerNotFoundError,
    QuizAttemptNotFoundError,
    BadRequest,
    RedisCacheNotFoundError,
)
from app.repository.membership import MembershipRepository
from app.repository.quiz import QuizRepository
from app.repository.question import QuestionRepository
from app.repository.answer import AnswerRepository
from app.schemas.quiz_attempt import QuizSubmission, QuizAttemptResponse
from app.services.notification import NotificationService
from app.services.redis import RedisService

logger = logging.getLogger(__name__)


class QuizService:
    def __init__(
        self,
        repo: QuizRepository,
        membership_repo: MembershipRepository,
        question_repo: QuestionRepository,
        answer_repo: AnswerRepository,
        quiz_attempt_repo: QuizAttemptRepository,
        redis_service: RedisService,
        notification_service: NotificationService,
    ):
        self.repo = repo
        self.membership_repo = membership_repo
        self.question_repo = question_repo
        self.answer_repo = answer_repo
        self.quiz_attempt_repo = quiz_attempt_repo
        self.redis_service = redis_service
        self.notification_service = notification_service

    async def create_quiz(
        self, user_id: int, company_id: int, quiz: CreateQuiz
    ) -> QuizResponse:
        await self._check_permissions(company_id, user_id)

        new_quiz = Quiz(
            company_id=company_id,
            title=quiz.title,
            description=quiz.description,
            frequency=quiz.frequency,
        )
        for question_data in quiz.questions:
            new_question = Question(title=question_data.title)
            for answer_data in question_data.answers:
                new_question.answers.append(
                    Answer(answer=answer_data.answer, correct=answer_data.correct)
                )
            new_quiz.questions.append(new_question)

        try:
            created_quiz = await self.repo.create(new_quiz)
            logger.info(f"New quiz created: {new_quiz.title}")

            members = await self.membership_repo.get_all_by_company_and_status(
                company_id=company_id,
                status=MembershipStatus.ACCEPTED,
            )
            await self.notification_service.create_for_members(
                user_ids=[m.user_id for m in members], quiz_title=quiz.title
            )
            await self.repo.commit()
            return await self.get_quiz_by_id(created_quiz.id, user_id)
        except DBError as e:
            logger.error(
                f"Failed to create quiz '{new_quiz.title}': {e}", exc_info=True
            )
            await self.repo.rollback()
            raise

    async def delete_quiz(self, user_id: int, company_id: int, quiz_id: int) -> bool:
        await self._check_permissions(company_id, user_id)

        quiz = await self.repo.get_by_id(id=quiz_id)
        if not quiz:
            raise QuizNotFoundError(quiz_id)

        try:
            await self.repo.delete(quiz)
            await self.repo.commit()
            logger.info(f"Quiz deleted: {quiz.title}")
            return True
        except DBError as e:
            logger.error(f"Failed to delete quiz id={quiz_id}: {e}", exc_info=True)
            await self.repo.rollback()
            raise

    async def get_quiz_by_id(self, quiz_id: int, user_id: int) -> QuizResponse:
        quiz = await self.repo.get_by_id(id=quiz_id)
        if not quiz:
            raise QuizNotFoundError(quiz_id)
        await self._check_member(quiz.company_id, user_id)
        return QuizResponse.model_validate(quiz)

    async def _get_quiz_raw(self, quiz_id: int, user_id: int) -> Quiz:
        quiz = await self.repo.get_by_id(id=quiz_id)
        if not quiz:
            raise QuizNotFoundError(quiz_id)
        return quiz

    async def get_all_by_company(
        self, company_id: int, user_id: int, skip: int = 0, limit: int = 10
    ) -> list[QuizResponse]:
        await self._check_member(company_id, user_id)
        quizzes = await self.repo.get_by_company_id(
            company_id=company_id, skip=skip, limit=limit
        )
        return [QuizResponse.model_validate(quiz) for quiz in quizzes]

    async def update_quiz(
        self,
        company_id: int,
        user_id: int,
        quiz_id: int,
        quiz_in: UpdateQuiz,
    ) -> QuizResponse:
        await self._check_permissions(company_id, user_id)

        quiz = await self.repo.get_by_id(id=quiz_id)
        if not quiz:
            raise QuizNotFoundError(quiz_id)

        for key, value in quiz_in.model_dump(exclude_unset=True).items():
            setattr(quiz, key, value)

        try:
            updated_quiz = await self.repo.update(quiz)
            await self.repo.commit()
            logger.info(f"Quiz updated: {updated_quiz.title}")
            return await self.get_quiz_by_id(updated_quiz.id, user_id)
        except DBError as e:
            logger.error(f"Failed to update quiz id={quiz_id}: {e}", exc_info=True)
            await self.repo.rollback()
            raise

    async def add_question(
        self, user_id: int, quiz_id: int, question_in: CreateQuestion
    ) -> QuestionResponse:
        quiz = await self.repo.get_by_id(id=quiz_id)
        if not quiz:
            raise QuizNotFoundError(quiz_id)
        await self._check_permissions(quiz.company_id, user_id)

        new_question = Question(quiz_id=quiz_id, title=question_in.title)
        for answer_data in question_in.answers:
            new_question.answers.append(
                Answer(answer=answer_data.answer, correct=answer_data.correct)
            )

        try:
            created = await self.question_repo.create(new_question)
            await self.question_repo.commit()
            logger.info(f"Question added to quiz {quiz_id}")
            question = await self.question_repo.get_by_id(created.id)
            return QuestionResponse.model_validate(question)
        except DBError as e:
            logger.error(
                f"Failed to add question to quiz id={quiz_id}: {e}", exc_info=True
            )
            await self.question_repo.rollback()
            raise

    async def update_question(
        self, user_id: int, question_id: int, question_in: UpdateQuestion
    ) -> QuestionResponse:
        question = await self.question_repo.get_by_id(id=question_id)
        if not question:
            raise QuestionNotFoundError(question_id)
        await self._check_permissions(
            await self._get_company_id_for_question(question), user_id
        )

        for key, value in question_in.model_dump(exclude_unset=True).items():
            setattr(question, key, value)

        try:
            updated = await self.question_repo.update(question)
            await self.question_repo.commit()
            question = await self.question_repo.get_by_id(updated.id)
            return QuestionResponse.model_validate(question)
        except DBError as e:
            logger.error(
                f"Failed to update question id={question_id}: {e}", exc_info=True
            )
            await self.question_repo.rollback()
            raise

    async def delete_question(self, user_id: int, question_id: int) -> bool:
        question = await self.question_repo.get_by_id(id=question_id)
        if not question:
            raise QuestionNotFoundError(question_id)
        await self._check_permissions(
            await self._get_company_id_for_question(question), user_id
        )

        try:
            await self.question_repo.delete(question)
            await self.question_repo.commit()
            logger.info(f"Question {question_id} deleted")
            return True
        except DBError as e:
            logger.error(
                f"Failed to delete question id={question_id}: {e}", exc_info=True
            )
            await self.question_repo.rollback()
            raise

    async def add_answer(
        self, user_id: int, question_id: int, answer_in: AnswerSchema
    ) -> AnswerResponse:
        question = await self.question_repo.get_by_id(id=question_id)
        if not question:
            raise QuestionNotFoundError(question_id)
        await self._check_permissions(
            await self._get_company_id_for_question(question), user_id
        )

        new_answer = Answer(
            question_id=question_id,
            answer=answer_in.answer,
            correct=answer_in.correct,
        )
        try:
            created = await self.answer_repo.create(new_answer)
            await self.answer_repo.commit()
            logger.info(f"Answer added to question {question_id}")
            return AnswerResponse.model_validate(created)
        except DBError as e:
            logger.error(
                f"Failed to add answer to question id={question_id}: {e}", exc_info=True
            )
            await self.answer_repo.rollback()
            raise

    async def update_answer(
        self, user_id: int, answer_id: int, answer_in: UpdateAnswer
    ) -> AnswerResponse:
        answer = await self.answer_repo.get_by_id(id=answer_id)
        if not answer:
            raise AnswerNotFoundError(answer_id)
        await self._check_permissions(
            await self._get_company_id_for_answer(answer), user_id
        )

        for key, value in answer_in.model_dump(exclude_unset=True).items():
            setattr(answer, key, value)

        try:
            updated = await self.answer_repo.update(answer)
            await self.answer_repo.commit()
            return AnswerResponse.model_validate(updated)
        except DBError as e:
            logger.error(f"Failed to update answer id={answer_id}: {e}", exc_info=True)
            await self.answer_repo.rollback()
            raise

    async def delete_answer(self, user_id: int, answer_id: int) -> bool:
        answer = await self.answer_repo.get_by_id(id=answer_id)
        if not answer:
            raise AnswerNotFoundError(answer_id)
        await self._check_permissions(
            await self._get_company_id_for_answer(answer), user_id
        )

        try:
            await self.answer_repo.delete(answer)
            await self.answer_repo.commit()
            logger.info(f"Answer {answer_id} deleted")
            return True
        except DBError as e:
            logger.error(f"Failed to delete answer id={answer_id}: {e}", exc_info=True)
            await self.answer_repo.rollback()
            raise

    async def get_attempt_by_id(
        self, attempt_id: int, user_id: int
    ) -> QuizAttemptResponse:
        try:
            quiz_attempt = await self.redis_service.get_quiz_attempt(attempt_id)
            if user_id != quiz_attempt.user_id:
                await self._check_permissions(quiz_attempt.company_id, user_id)
            return quiz_attempt
        except RedisCacheNotFoundError:
            quiz_attempt = await self.quiz_attempt_repo.get_by_id(id=attempt_id)
            if not quiz_attempt:
                raise QuizAttemptNotFoundError(attempt_id)
            if user_id != quiz_attempt.user_id:
                await self._check_permissions(quiz_attempt.company_id, user_id)
            return QuizAttemptResponse.model_validate(quiz_attempt)

    async def submit_quiz(
        self, user_id: int, quiz_id: int, company_id, quiz_attempt: QuizSubmission
    ) -> QuizAttemptResponse:
        await self._check_member(company_id, user_id)
        quiz = await self._get_quiz_raw(quiz_id=quiz_id, user_id=user_id)

        if not quiz.questions:
            raise BadRequest("Cannot submit attempt for a quiz without questions")

        validation_dict = {
            question.id: {answer.id for answer in question.answers}
            for question in quiz.questions
        }

        submitted_ids = [a.question_id for a in quiz_attempt.answers]
        if len(submitted_ids) != len(set(submitted_ids)):
            raise BadRequest("Duplicate answers for the same question")
        if set(answer.question_id for answer in quiz_attempt.answers) != set(
            validation_dict
        ):
            raise BadRequest(
                "Either question(s) not answered or question(s) of different quiz answered"
            )
        for user_answer in quiz_attempt.answers:
            if user_answer.answer_id not in validation_dict[user_answer.question_id]:
                raise BadRequest("Answer does not belong to the question")

        answer_map = {
            answer.id: answer.correct
            for question in quiz.questions
            for answer in question.answers
        }

        attempt = QuizAttempt(
            quiz_id=quiz_id,
            user_id=user_id,
            company_id=company_id,
            score=0.0,
        )
        current_count = 0

        for user_submit in quiz_attempt.answers:
            is_correct = answer_map[user_submit.answer_id]
            current_count += is_correct

            user_answer = UserAnswer(
                question_id=user_submit.question_id,
                answer_id=user_submit.answer_id,
                correct=is_correct,
            )
            attempt.answers.append(user_answer)

        attempt.score = current_count / len(quiz.questions)
        try:
            submitted_quiz = await self.quiz_attempt_repo.create(attempt)
            await self.quiz_attempt_repo.commit()
            logger.info(f"Quiz attempt submitted: {submitted_quiz.took_at}")
            result = await self.get_attempt_by_id(submitted_quiz.id, user_id)
            await self.redis_service.store_quiz_attempt(result)
            return result
        except DBError as e:
            logger.error(
                f"Failed to submit quiz attempt for user id={user_id}, quiz id={quiz_id}: {e}",
                exc_info=True,
            )
            await self.quiz_attempt_repo.rollback()
            raise

    async def count_score_in_company(self, user_id: int, company_id: int) -> float:
        correct_answers = 0
        total_questions = 0

        await self._check_member(company_id, user_id)
        quiz_attempts = await self.quiz_attempt_repo.get_all_by_user_and_company_id(
            user_id=user_id, company_id=company_id
        )

        for attempt in quiz_attempts:
            for user_answer in attempt.answers:
                correct_answers += user_answer.correct
            total_questions += len(attempt.answers)

        if total_questions == 0:
            raise BadRequest("Cannot score without questions")
        score = correct_answers / total_questions
        return score

    async def count_scores_in_all_quizzes(self, user_id: int) -> list[QuizScoreSummary]:
        quiz_attempts = await self.quiz_attempt_repo.get_by_user_id(user_id=user_id)
        grouped: dict[int, list[QuizAttempt]] = {}
        for attempt in quiz_attempts:
            grouped.setdefault(attempt.quiz_id, []).append(attempt)

        result = []
        for quiz_id, attempts in grouped.items():
            scores = [a.score for a in attempts]
            result.append(
                QuizScoreSummary(
                    quiz_id=quiz_id,
                    average_score=sum(scores) / len(scores),
                    attempts_count=len(attempts),
                    first_taken=min(a.took_at for a in attempts),
                    last_taken=max(a.took_at for a in attempts),
                )
            )
        return result

    async def get_member_scores(
        self,
        requester_id: int,
        company_id: int,
    ) -> list[UserScoreTrend]:
        await self._check_permissions(company_id=company_id, user_id=requester_id)

        quiz_attempts = await self.quiz_attempt_repo.get_all_by_company_id(
            company_id=company_id
        )
        grouped: dict[int, list[QuizAttempt]] = {}
        for attempt in quiz_attempts:
            grouped.setdefault(attempt.user_id, []).append(attempt)

        result = []
        for user_id, user_attempts in grouped.items():
            scores = [a.score for a in user_attempts]
            result.append(
                UserScoreTrend(
                    user_id=user_id,
                    average_score=sum(scores) / len(scores),
                    weekly_trend=self._weekly_trend(user_attempts),
                )
            )
        return result

    async def get_user_scores(
        self,
        requester_id: int,
        user_id: int,
        company_id: int,
    ) -> list[QuizScoreTrend]:
        await self._check_permissions(company_id=company_id, user_id=requester_id)

        quiz_attempts = await self.quiz_attempt_repo.get_all_by_user_and_company_id(
            user_id=user_id, company_id=company_id
        )
        grouped: dict[int, list[QuizAttempt]] = {}
        for attempt in quiz_attempts:
            grouped.setdefault(attempt.quiz_id, []).append(attempt)

        result = []
        for quiz_id, user_attempts in grouped.items():
            scores = [a.score for a in user_attempts]
            result.append(
                QuizScoreTrend(
                    quiz_id=quiz_id,
                    average_score=sum(scores) / len(scores),
                    weekly_trend=self._weekly_trend(user_attempts),
                )
            )
        return result

    async def get_users_last_attempts(
        self, requester_id: int, company_id: int
    ) -> list[MemberLastAttempt]:
        await self._check_permissions(company_id=company_id, user_id=requester_id)

        members = await self.membership_repo.get_all_by_company_and_status(
            company_id=company_id,
            status=MembershipStatus.ACCEPTED,
        )
        quiz_attempts = await self.quiz_attempt_repo.get_all_by_company_id(
            company_id=company_id
        )
        last_attempt_map: dict[int, datetime] = {}
        for attempt in quiz_attempts:
            existing = last_attempt_map.get(attempt.user_id)
            if existing is None or attempt.took_at > existing:
                last_attempt_map[attempt.user_id] = attempt.took_at

        return [
            MemberLastAttempt(
                user_id=member.user_id,
                last_taken=last_attempt_map.get(member.user_id),
            )
            for member in members
        ]

    async def count_score_global(self, user_id: int) -> float:
        correct_answers = 0
        total_questions = 0

        quiz_attempts = await self.quiz_attempt_repo.get_by_user_id(user_id=user_id)

        for attempt in quiz_attempts:
            for user_answer in attempt.answers:
                correct_answers += user_answer.correct
            total_questions += len(attempt.answers)

        if total_questions == 0:
            raise BadRequest("Cannot score without questions")
        score = correct_answers / total_questions
        return score

    def _weekly_trend(self, attempts: list) -> list[WeeklyScore]:
        weeks = defaultdict(list)
        for attempt in attempts:
            week_start = attempt.took_at.date() - timedelta(
                days=attempt.took_at.weekday()
            )
            weeks[week_start].append(attempt.score)
        return [
            WeeklyScore(week_start=w, average_score=sum(s) / len(s))
            for w, s in sorted(weeks.items())
        ]

    async def _check_permissions(self, company_id: int, user_id: int):
        member = await self.membership_repo.get_by_ids(user_id, company_id)
        if not member:
            raise MemberNotFoundError(user_id)
        if member.role not in (Role.ADMIN, Role.OWNER):
            raise PermissionDeniedError()

    async def _check_member(self, company_id: int, user_id: int):
        member = await self.membership_repo.get_by_ids(user_id, company_id)
        if not member:
            raise PermissionDeniedError()

    async def _get_company_id_for_question(self, question: Question) -> int:
        quiz = await self.repo.get_by_id(question.quiz_id)
        return quiz.company_id

    async def _get_company_id_for_answer(self, answer: Answer) -> int:
        question = await self.question_repo.get_by_id(answer.question_id)
        return await self._get_company_id_for_question(question)
