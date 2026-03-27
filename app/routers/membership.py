import logging
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends

from app.schemas.membership import (
    MembershipBase,
    MembershipRead,
    MembershipUpdateStatus,
)
from app.schemas.user import UsersDetail
from app.services.membership import MembershipService
from app.models.membership import Role
from app.api.dependencies import get_membership_service, get_current_user

logger = logging.getLogger(__name__)

membership_router = APIRouter(tags=["membership"])


@membership_router.get(
    "/me/invitations",
    status_code=HTTPStatus.OK,
    response_model=list[MembershipRead],
)
async def get_my_invitations(
    service: Annotated[MembershipService, Depends(get_membership_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    skip: int = 0,
    limit: int = 10,
):
    return await service.get_all(
        current_user.id, is_invitation=True, skip=skip, limit=limit
    )


@membership_router.get(
    "/me/requests",
    status_code=HTTPStatus.OK,
    response_model=list[MembershipRead],
)
async def get_my_requests(
    service: Annotated[MembershipService, Depends(get_membership_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    skip: int = 0,
    limit: int = 10,
):
    return await service.get_all(
        current_user.id, is_invitation=False, skip=skip, limit=limit
    )


@membership_router.get(
    "/companies/{company_id}/members",
    status_code=HTTPStatus.OK,
    response_model=list[MembershipRead],
)
async def get_members(
    company_id: int,
    service: Annotated[MembershipService, Depends(get_membership_service)],
    skip: int = 0,
    limit: int = 10,
):
    return await service.get_all_members(company_id, skip=skip, limit=limit)


@membership_router.get(
    "/companies/{company_id}/members/admins",
    status_code=HTTPStatus.OK,
    response_model=list[MembershipRead],
)
async def get_admin_members(
    company_id: int,
    service: Annotated[MembershipService, Depends(get_membership_service)],
    skip: int = 0,
    limit: int = 10,
):
    return await service.get_all_admins(company_id, skip=skip, limit=limit)


@membership_router.delete(
    "/companies/{company_id}/members/me",
    status_code=HTTPStatus.NO_CONTENT,
)
async def leave_company(
    company_id: int,
    service: Annotated[MembershipService, Depends(get_membership_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
):
    await service.leave_company(company_id, current_user.id)


@membership_router.delete(
    "/companies/{company_id}/members/{user_id}",
    status_code=HTTPStatus.NO_CONTENT,
)
async def remove_member(
    company_id: int,
    user_id: int,
    service: Annotated[MembershipService, Depends(get_membership_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
):
    await service.remove_member(company_id, user_id, current_user.id)


@membership_router.patch(
    "/companies/{company_id}/members/{user_id}/role",
    status_code=HTTPStatus.OK,
    response_model=MembershipRead,
)
async def change_role(
    company_id: int,
    user_id: int,
    service: Annotated[MembershipService, Depends(get_membership_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    role: Role,
):
    return await service.change_role(company_id, user_id, current_user.id, role)


@membership_router.get(
    "/companies/{company_id}/invitations",
    status_code=HTTPStatus.OK,
    response_model=list[MembershipRead],
)
async def get_company_invitations(
    company_id: int,
    service: Annotated[MembershipService, Depends(get_membership_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    skip: int = 0,
    limit: int = 10,
):
    return await service.get_all_users(
        current_user.id, company_id, is_invitation=True, skip=skip, limit=limit
    )


@membership_router.post(
    "/companies/{company_id}/invitations/{user_id}",
    status_code=HTTPStatus.CREATED,
    response_model=MembershipRead,
)
async def invite_user(
    company_id: int,
    user_id: int,
    service: Annotated[MembershipService, Depends(get_membership_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
):
    return await service.invite_user(
        MembershipBase(user_id=user_id, company_id=company_id), current_user.id
    )


@membership_router.delete(
    "/companies/{company_id}/invitations/{user_id}",
    status_code=HTTPStatus.NO_CONTENT,
)
async def cancel_invitation(
    company_id: int,
    user_id: int,
    service: Annotated[MembershipService, Depends(get_membership_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
):
    await service.cancel_invitation(company_id, user_id, current_user.id)


@membership_router.patch(
    "/invitations/respond",
    status_code=HTTPStatus.OK,
    response_model=MembershipRead,
)
async def respond_to_invitation(
    body: MembershipUpdateStatus,
    service: Annotated[MembershipService, Depends(get_membership_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
):
    return await service.respond_to_invitation(current_user.id, body)


@membership_router.get(
    "/companies/{company_id}/requests",
    status_code=HTTPStatus.OK,
    response_model=list[MembershipRead],
)
async def get_company_requests(
    company_id: int,
    service: Annotated[MembershipService, Depends(get_membership_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    skip: int = 0,
    limit: int = 10,
):
    return await service.get_all_users(
        current_user.id, company_id, is_invitation=False, skip=skip, limit=limit
    )


@membership_router.post(
    "/companies/{company_id}/requests",
    status_code=HTTPStatus.CREATED,
    response_model=MembershipRead,
)
async def request_membership(
    company_id: int,
    service: Annotated[MembershipService, Depends(get_membership_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
):
    return await service.request_membership(company_id, current_user.id)


@membership_router.delete(
    "/companies/{company_id}/requests/me",
    status_code=HTTPStatus.NO_CONTENT,
)
async def cancel_request(
    company_id: int,
    service: Annotated[MembershipService, Depends(get_membership_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
):
    await service.cancel_request(company_id, current_user.id)


@membership_router.patch(
    "/requests/handle",
    status_code=HTTPStatus.OK,
    response_model=MembershipRead,
)
async def handle_membership_request(
    body: MembershipUpdateStatus,
    service: Annotated[MembershipService, Depends(get_membership_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
):
    return await service.handle_membership_request(current_user.id, body)
