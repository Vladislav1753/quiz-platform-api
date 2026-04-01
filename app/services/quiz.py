import logging

from app.models.answer import Answer
from app.models.membership import Role
from app.models.question import Question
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
)
from app.repository.membership import MembershipRepository
from app.repository.quiz import QuizRepository
from app.repository.question import QuestionRepository
from app.repository.answer import AnswerRepository

logger = logging.getLogger(__name__)


class QuizService:
    def __init__(
        self,
        repo: QuizRepository,
        membership_repo: MembershipRepository,
        question_repo: QuestionRepository,
        answer_repo: AnswerRepository,
    ):
        self.repo = repo
        self.membership_repo = membership_repo
        self.question_repo = question_repo
        self.answer_repo = answer_repo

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
            await self.repo.commit()
            logger.info(f"New quiz created: {new_quiz.title}")
            return await self.get_quiz_by_id(created_quiz.id, user_id)
        except DBError:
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
        except DBError:
            await self.repo.rollback()
            raise

    async def get_quiz_by_id(self, quiz_id: int, user_id: int) -> QuizResponse:
        quiz = await self.repo.get_by_id(id=quiz_id)
        if not quiz:
            raise QuizNotFoundError(quiz_id)
        await self._check_member(quiz.company_id, user_id)
        return QuizResponse.model_validate(quiz)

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
        except DBError:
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
        except DBError:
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
        except DBError:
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
        except DBError:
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
        except DBError:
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
        except DBError:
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
        except DBError:
            await self.answer_repo.rollback()
            raise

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
