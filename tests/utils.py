import uuid
from app.schemas.user import SignUp
from app.schemas.quiz import CreateQuiz
from app.schemas.question import Question
from app.schemas.answer import Answer
from app.schemas.company import CompanyCreate


def generate_company_data() -> CompanyCreate:
    unique_suffix = str(uuid.uuid4())[:8]
    return CompanyCreate(
        name=f"Test Corp {unique_suffix}",
        description=f"Description {unique_suffix}",
        is_visible=True,
    )


def generate_signup_data() -> SignUp:
    unique_suffix = str(uuid.uuid4())[:8]
    return SignUp(
        username=f"srv_user_{unique_suffix}",
        email=f"srv_{unique_suffix}@example.com",
        password="servicepassword",
    )


def generate_quiz_data() -> CreateQuiz:
    return CreateQuiz(
        title="Sample Quiz",
        description="Description for testing",
        frequency=24,
        questions=[
            Question(
                title="Question 1",
                answers=[
                    Answer(answer="Option A", correct=True),
                    Answer(answer="Option B", correct=False),
                ],
            ),
            Question(
                title="Question 2",
                answers=[
                    Answer(answer="Option C", correct=False),
                    Answer(answer="Option D", correct=True),
                ],
            ),
        ],
    )
