import pytest

from app.core.exceptions import (
    PermissionDeniedError,
    InvitationAlreadyExistsError,
    BadRequest,
    InvitationNotFoundError,
    RequestNotFoundError,
    RequestAlreadyExistsError,
)
from app.models.membership import MembershipStatus, Role
from app.schemas.membership import MembershipBase, MembershipUpdateStatus
from app.services.membership import MembershipService


@pytest.mark.anyio
async def test_invite_user(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    target = await create_user()

    result = await membership_service.invite_user(
        MembershipBase(user_id=target.id, company_id=company.id), owner.id
    )

    assert result.user_id == target.id
    assert result.company_id == company.id
    assert result.status == MembershipStatus.INVITED


@pytest.mark.anyio
async def test_invite_user_already_invited(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    target = await create_user()

    data = MembershipBase(user_id=target.id, company_id=company.id)
    await membership_service.invite_user(data, owner.id)

    with pytest.raises(InvitationAlreadyExistsError):
        await membership_service.invite_user(data, owner.id)


@pytest.mark.anyio
async def test_invite_user_already_member(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    target = await create_user()

    data = MembershipBase(user_id=target.id, company_id=company.id)
    await membership_service.invite_user(data, owner.id)
    await membership_service.respond_to_invitation(
        target.id,
        MembershipUpdateStatus(
            user_id=target.id, company_id=company.id, status=MembershipStatus.ACCEPTED
        ),
    )

    with pytest.raises(BadRequest):
        await membership_service.invite_user(data, owner.id)


@pytest.mark.anyio
async def test_invite_user_permission_denied(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    non_owner = await create_user()
    target = await create_user()

    with pytest.raises(PermissionDeniedError):
        await membership_service.invite_user(
            MembershipBase(user_id=target.id, company_id=company.id), non_owner.id
        )


@pytest.mark.anyio
async def test_cancel_invitation(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    target = await create_user()

    await membership_service.invite_user(
        MembershipBase(user_id=target.id, company_id=company.id), owner.id
    )
    await membership_service.cancel_invitation(company.id, target.id, owner.id)

    invitations = await membership_service.get_all_users(
        owner.id, company.id, is_invitation=True
    )
    assert all(m.user_id != target.id for m in invitations)


@pytest.mark.anyio
async def test_respond_to_invitation_accept(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    target = await create_user()

    await membership_service.invite_user(
        MembershipBase(user_id=target.id, company_id=company.id), owner.id
    )
    result = await membership_service.respond_to_invitation(
        target.id,
        MembershipUpdateStatus(
            user_id=target.id, company_id=company.id, status=MembershipStatus.ACCEPTED
        ),
    )

    assert result.status == MembershipStatus.ACCEPTED


@pytest.mark.anyio
async def test_respond_to_invitation_decline(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    target = await create_user()

    await membership_service.invite_user(
        MembershipBase(user_id=target.id, company_id=company.id), owner.id
    )
    result = await membership_service.respond_to_invitation(
        target.id,
        MembershipUpdateStatus(
            user_id=target.id, company_id=company.id, status=MembershipStatus.DECLINED
        ),
    )

    assert result.status == MembershipStatus.DECLINED


@pytest.mark.anyio
async def test_respond_to_invitation_not_invited(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    target = await create_user()

    with pytest.raises(InvitationNotFoundError):
        await membership_service.respond_to_invitation(
            target.id,
            MembershipUpdateStatus(
                user_id=target.id,
                company_id=company.id,
                status=MembershipStatus.ACCEPTED,
            ),
        )


@pytest.mark.anyio
async def test_request_membership(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    requester = await create_user()

    result = await membership_service.request_membership(company.id, requester.id)

    assert result.user_id == requester.id
    assert result.status == MembershipStatus.REQUESTED


@pytest.mark.anyio
async def test_request_membership_duplicate(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    requester = await create_user()

    await membership_service.request_membership(company.id, requester.id)

    with pytest.raises(RequestAlreadyExistsError):
        await membership_service.request_membership(company.id, requester.id)


@pytest.mark.anyio
async def test_cancel_request(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    requester = await create_user()

    await membership_service.request_membership(company.id, requester.id)
    await membership_service.cancel_request(company.id, requester.id)

    requests = await membership_service.get_all_users(
        owner.id, company.id, is_invitation=False
    )
    assert all(m.user_id != requester.id for m in requests)


@pytest.mark.anyio
async def test_cancel_request_not_found(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    requester = await create_user()

    with pytest.raises(RequestNotFoundError):
        await membership_service.cancel_request(company.id, requester.id)


@pytest.mark.anyio
async def test_handle_membership_request_accept(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    requester = await create_user()

    await membership_service.request_membership(company.id, requester.id)
    result = await membership_service.handle_membership_request(
        owner.id,
        MembershipUpdateStatus(
            user_id=requester.id,
            company_id=company.id,
            status=MembershipStatus.ACCEPTED,
        ),
    )

    assert result.status == MembershipStatus.ACCEPTED


@pytest.mark.anyio
async def test_handle_membership_request_decline(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    requester = await create_user()

    await membership_service.request_membership(company.id, requester.id)
    result = await membership_service.handle_membership_request(
        owner.id,
        MembershipUpdateStatus(
            user_id=requester.id,
            company_id=company.id,
            status=MembershipStatus.DECLINED,
        ),
    )

    assert result.status == MembershipStatus.DECLINED


@pytest.mark.anyio
async def test_handle_membership_request_permission_denied(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    requester = await create_user()
    non_owner = await create_user()

    await membership_service.request_membership(company.id, requester.id)

    with pytest.raises(PermissionDeniedError):
        await membership_service.handle_membership_request(
            non_owner.id,
            MembershipUpdateStatus(
                user_id=requester.id,
                company_id=company.id,
                status=MembershipStatus.ACCEPTED,
            ),
        )


@pytest.mark.anyio
async def test_handle_membership_request_not_found(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    requester = await create_user()

    with pytest.raises(RequestNotFoundError):
        await membership_service.handle_membership_request(
            owner.id,
            MembershipUpdateStatus(
                user_id=requester.id,
                company_id=company.id,
                status=MembershipStatus.ACCEPTED,
            ),
        )


@pytest.mark.anyio
async def test_remove_member(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    member = await create_user()

    await membership_service.request_membership(company.id, member.id)
    await membership_service.handle_membership_request(
        owner.id,
        MembershipUpdateStatus(
            user_id=member.id, company_id=company.id, status=MembershipStatus.ACCEPTED
        ),
    )
    await membership_service.remove_member(company.id, member.id, owner.id)

    members = await membership_service.get_all_members(company.id)
    assert all(m.user_id != member.id for m in members)


@pytest.mark.anyio
async def test_remove_member_permission_denied(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    member = await create_user()
    non_owner = await create_user()

    await membership_service.request_membership(company.id, member.id)
    await membership_service.handle_membership_request(
        owner.id,
        MembershipUpdateStatus(
            user_id=member.id, company_id=company.id, status=MembershipStatus.ACCEPTED
        ),
    )

    with pytest.raises(PermissionDeniedError):
        await membership_service.remove_member(company.id, member.id, non_owner.id)


@pytest.mark.anyio
async def test_leave_company(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    member = await create_user()

    await membership_service.request_membership(company.id, member.id)
    await membership_service.handle_membership_request(
        owner.id,
        MembershipUpdateStatus(
            user_id=member.id, company_id=company.id, status=MembershipStatus.ACCEPTED
        ),
    )
    await membership_service.leave_company(company.id, member.id)

    members = await membership_service.get_all_members(company.id)
    assert all(m.user_id != member.id for m in members)


@pytest.mark.anyio
async def test_leave_company_not_member(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    non_member = await create_user()

    with pytest.raises(BadRequest):
        await membership_service.leave_company(company.id, non_member.id)


@pytest.mark.anyio
async def test_get_my_invitations(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    target = await create_user()

    await membership_service.invite_user(
        MembershipBase(user_id=target.id, company_id=company.id), owner.id
    )

    invitations = await membership_service.get_all(target.id, is_invitation=True)
    assert any(m.company_id == company.id for m in invitations)


@pytest.mark.anyio
async def test_get_my_requests(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    requester = await create_user()

    await membership_service.request_membership(company.id, requester.id)

    requests = await membership_service.get_all(requester.id, is_invitation=False)
    assert any(m.company_id == company.id for m in requests)


@pytest.mark.anyio
async def test_get_company_invitations(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    target = await create_user()

    await membership_service.invite_user(
        MembershipBase(user_id=target.id, company_id=company.id), owner.id
    )

    invitations = await membership_service.get_all_users(
        owner.id, company.id, is_invitation=True
    )
    assert any(m.user_id == target.id for m in invitations)


@pytest.mark.anyio
async def test_get_company_requests(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    requester = await create_user()

    await membership_service.request_membership(company.id, requester.id)

    requests = await membership_service.get_all_users(
        owner.id, company.id, is_invitation=False
    )
    assert any(m.user_id == requester.id for m in requests)


@pytest.mark.anyio
async def test_get_all_members_with_pagination(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)

    for _ in range(3):
        member = await create_user()
        await membership_service.request_membership(company.id, member.id)
        await membership_service.handle_membership_request(
            owner.id,
            MembershipUpdateStatus(
                user_id=member.id,
                company_id=company.id,
                status=MembershipStatus.ACCEPTED,
            ),
        )

    page1 = await membership_service.get_all_members(company.id, skip=0, limit=2)
    page2 = await membership_service.get_all_members(company.id, skip=2, limit=2)

    assert len(page1) == 2
    assert len(page2) >= 1
    assert all(m.status == MembershipStatus.ACCEPTED for m in page1 + page2)


@pytest.mark.anyio
async def test_assign_admin(
    membership_service: MembershipService, create_user, create_company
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

    admin = await membership_service.change_role(
        company_id=company.id, user_id=user.id, owner_id=owner.id, role=Role.ADMIN
    )

    assert admin.role == Role.ADMIN


@pytest.mark.anyio
async def test_remove_admin(
    membership_service: MembershipService, create_user, create_company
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

    admin = await membership_service.change_role(
        company_id=company.id, user_id=user.id, owner_id=owner.id, role=Role.ADMIN
    )
    assert admin.role == Role.ADMIN

    member = await membership_service.change_role(
        company_id=company.id, user_id=user.id, owner_id=owner.id, role=Role.MEMBER
    )
    assert member.role == Role.MEMBER


@pytest.mark.anyio
async def test_get_admins(
    membership_service: MembershipService, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)

    for _ in range(3):
        member = await create_user()
        await membership_service.request_membership(company.id, member.id)
        await membership_service.handle_membership_request(
            owner.id,
            MembershipUpdateStatus(
                user_id=member.id,
                company_id=company.id,
                status=MembershipStatus.ACCEPTED,
            ),
        )
        await membership_service.change_role(
            company_id=company.id, user_id=member.id, owner_id=owner.id, role=Role.ADMIN
        )

    admins = await membership_service.get_all_admins(company.id)

    assert len(admins) == 3
    assert all(a.role == Role.ADMIN for a in admins)
