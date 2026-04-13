import pytest

from app.core.exceptions import PermissionDeniedError
from app.models.membership import MembershipStatus
from app.schemas.membership import MembershipBase, MembershipUpdateStatus
from app.services.membership import MembershipService
from app.services.notification import NotificationService
from app.services.quiz import QuizService
from tests.utils import generate_quiz_data


@pytest.mark.anyio
async def test_get_notifications(
    quiz_service: QuizService,
    notification_service: NotificationService,
    membership_service: MembershipService,
    create_user,
    create_company,
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)

    user = await create_user()

    await membership_service.invite_user(
        MembershipBase(user_id=user.id, company_id=company.id), owner.id
    )

    await membership_service.respond_to_invitation(
        user.id,
        MembershipUpdateStatus(
            user_id=user.id, company_id=company.id, status=MembershipStatus.ACCEPTED
        ),
    )

    quiz_data = generate_quiz_data()
    await quiz_service.create_quiz(
        user_id=owner.id, company_id=company.id, quiz=quiz_data
    )

    notifications = await notification_service.get_user_notifications(user_id=user.id)
    assert len(notifications) == 1
    assert notifications[0].user_id == user.id
    assert notifications[0].is_read == False


@pytest.mark.anyio
async def test_get_zero_notifications(
    quiz_service: QuizService,
    notification_service: NotificationService,
    membership_service: MembershipService,
    create_user,
    create_company,
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)

    user = await create_user()

    await membership_service.invite_user(
        MembershipBase(user_id=user.id, company_id=company.id), owner.id
    )

    await membership_service.respond_to_invitation(
        user.id,
        MembershipUpdateStatus(
            user_id=user.id, company_id=company.id, status=MembershipStatus.ACCEPTED
        ),
    )

    notifications = await notification_service.get_user_notifications(user_id=user.id)
    assert len(notifications) == 0


@pytest.mark.anyio
async def test_mark_as_read(
    quiz_service: QuizService,
    notification_service: NotificationService,
    membership_service: MembershipService,
    create_user,
    create_company,
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)

    user = await create_user()

    await membership_service.invite_user(
        MembershipBase(user_id=user.id, company_id=company.id), owner.id
    )

    await membership_service.respond_to_invitation(
        user.id,
        MembershipUpdateStatus(
            user_id=user.id, company_id=company.id, status=MembershipStatus.ACCEPTED
        ),
    )

    quiz_data = generate_quiz_data()
    await quiz_service.create_quiz(
        user_id=owner.id, company_id=company.id, quiz=quiz_data
    )

    notification = await notification_service.get_user_notifications(user_id=user.id)

    read_notification = await notification_service.mark_as_read(
        id=notification[0].id, user_id=user.id
    )

    assert read_notification.is_read == True
    assert read_notification.user_id == user.id


@pytest.mark.anyio
async def test_mark_as_read_wrong_user(
    quiz_service: QuizService,
    notification_service: NotificationService,
    membership_service: MembershipService,
    create_user,
    create_company,
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)

    user = await create_user()

    await membership_service.invite_user(
        MembershipBase(user_id=user.id, company_id=company.id), owner.id
    )

    await membership_service.respond_to_invitation(
        user.id,
        MembershipUpdateStatus(
            user_id=user.id, company_id=company.id, status=MembershipStatus.ACCEPTED
        ),
    )

    quiz_data = generate_quiz_data()
    await quiz_service.create_quiz(
        user_id=owner.id, company_id=company.id, quiz=quiz_data
    )

    notifications = await notification_service.get_user_notifications(user_id=user.id)

    with pytest.raises(PermissionDeniedError):
        await notification_service.mark_as_read(
            id=notifications[0].id, user_id=owner.id
        )
