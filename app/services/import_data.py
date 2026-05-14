import logging
from io import BytesIO

import openpyxl

from app.models.answer import Answer
from app.models.membership import Role
from app.models.question import Question

from app.models.quiz import Quiz
from app.core.exceptions import (
    PermissionDeniedError,
    MemberNotFoundError,
    DBError,
)
from app.repository.membership import MembershipRepository
from app.repository.quiz import QuizRepository
from app.repository.question import QuestionRepository

logger = logging.getLogger(__name__)


class ImportService:
    def __init__(
        self,
        repo: QuizRepository,
        membership_repo: MembershipRepository,
        question_repo: QuestionRepository,
    ):
        self.repo = repo
        self.membership_repo = membership_repo
        self.question_repo = question_repo

    async def import_quiz(
        self, user_id: int, company_id: int, file_content: bytes
    ) -> dict:
        await self._check_permissions(company_id, user_id)
        quizzes_data = self._parse_excel(file_content)

        created = 0
        updated = 0

        for quiz_data in quizzes_data:
            quiz = await self.repo.get_by_title_company_id(
                title=quiz_data["title"], company_id=company_id
            )
            if quiz is None:
                new_quiz = Quiz(
                    company_id=company_id,
                    title=quiz_data["title"],
                    description=quiz_data["description"],
                    frequency=quiz_data["frequency"],
                )
                for q_title, answers_data in quiz_data["questions"].items():
                    question = Question(title=q_title)
                    question.answers = [
                        Answer(answer=a["answer"], correct=a["correct"])
                        for a in answers_data
                    ]
                    new_quiz.questions.append(question)
                await self.repo.create(new_quiz)
                created += 1
            else:
                quiz.description = quiz_data["description"]
                quiz.frequency = quiz_data["frequency"]

                excel_questions = set(quiz_data["questions"])

                quiz.questions = [
                    q for q in quiz.questions if q.title in excel_questions
                ]

                for q_title, answers_data in quiz_data["questions"].items():
                    question = await self.question_repo.get_by_title_and_quiz_id(
                        title=q_title, quiz_id=quiz.id
                    )
                    if question is None:
                        new_q = Question(title=q_title, quiz_id=quiz.id)
                        new_q.answers = [
                            Answer(answer=a["answer"], correct=a["correct"])
                            for a in answers_data
                        ]
                        quiz.questions.append(new_q)
                    else:
                        question.answers.clear()
                        question.answers.extend(
                            [
                                Answer(answer=a["answer"], correct=a["correct"])
                                for a in answers_data
                            ]
                        )
                await self.repo.update(quiz)
                updated += 1

        try:
            await self.repo.commit()
            return {
                "imported": created + updated,
                "created": created,
                "updated": updated,
            }
        except DBError as e:
            logger.error(f"Failed to import: {e}", exc_info=True)
            await self.repo.rollback()
            raise

    def _parse_excel(self, content: bytes) -> dict:
        workbook = openpyxl.load_workbook(BytesIO(content))
        quizzes = []

        for sheet in workbook.worksheets:
            rows = list(sheet.iter_rows(values_only=True))

            quiz_header_idx = None
            for i, row in enumerate(rows):
                normalized = [
                    str(c).strip().lower().rstrip(":") if c else "" for c in row
                ]
                if "title" in normalized:
                    quiz_header_idx = i
                    break

            if quiz_header_idx is None:
                continue

            quiz_header_row = rows[quiz_header_idx]
            quiz_col = {
                str(cell).strip().lower().rstrip(":"): idx
                for idx, cell in enumerate(quiz_header_row)
                if cell
            }

            quiz_value_row = rows[quiz_header_idx + 1]
            title = quiz_value_row[quiz_col["title"]]
            description = quiz_value_row[quiz_col["description"]]
            frequency = quiz_value_row[quiz_col["frequency"]]

            q_header_idx = None
            for i, row in enumerate(rows):
                normalized = [str(c).strip().lower() if c else "" for c in row]
                if "question_title" in normalized:
                    q_header_idx = i
                    break

            if q_header_idx is None:
                continue

            q_header_row = rows[q_header_idx]
            q_col = {
                str(cell).strip().lower(): idx
                for idx, cell in enumerate(q_header_row)
                if cell
            }

            questions = {}
            for row in rows[q_header_idx + 1 :]:
                q_title = row[q_col["question_title"]]
                answer = row[q_col["answer"]]
                is_correct = row[q_col["is_correct"]]

                if not q_title:
                    continue

                if q_title not in questions:
                    questions[q_title] = []

                questions[q_title].append(
                    {
                        "answer": answer,
                        "correct": is_correct is True
                        or str(is_correct).strip().lower() == "true",
                    }
                )

            quizzes.append(
                {
                    "title": title,
                    "description": description,
                    "frequency": frequency,
                    "questions": questions,
                }
            )

        return quizzes

    async def _check_permissions(self, company_id: int, user_id: int):
        member = await self.membership_repo.get_by_ids(user_id, company_id)
        if not member:
            raise MemberNotFoundError(user_id)
        if member.role not in (Role.ADMIN, Role.OWNER):
            raise PermissionDeniedError()
