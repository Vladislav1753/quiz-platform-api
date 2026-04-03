import logging
from typing import List
from app.models.membership import MembershipStatus, CompanyMember, Role
from app.schemas.membership import MembershipBase, MembershipUpdateStatus
from app.repository.membership import MembershipRepository
from app.repository.company import CompanyRepository
from app.core.exceptions import (
    DBError,
    PermissionDeniedError,
    CompanyNotFoundError,
    InvitationNotFoundError,
    InvitationAlreadyExistsError,
    BadRequest,
    RequestNotFoundError,
    RequestAlreadyExistsError,
    MemberNotFoundError,
)

logger = logging.getLogger(__name__)


class MembershipService:
    def __init__(
        self, membership_repo: MembershipRepository, company_repo: CompanyRepository
    ):
        self.membership_repo = membership_repo
        self.company_repo = company_repo

    async def change_role(
        self, company_id: int, user_id: int, owner_id: int, role: Role
    ) -> CompanyMember:
        await self._check_owner_permissions(company_id, owner_id)

        if role == Role.OWNER:
            raise BadRequest("Cannot change owner")

        member = await self.membership_repo.get_by_ids(user_id, company_id)
        if not member or member.status != MembershipStatus.ACCEPTED:
            raise MemberNotFoundError

        try:
            member.role = role
            await self.membership_repo.update(member)
            await self.membership_repo.session.commit()
            return member
        except DBError as e:
            logger.error(
                f"Failed to change the role of user id={user_id}: {e}", exc_info=True
            )
            await self.membership_repo.rollback()
            raise

    async def invite_user(
        self, data: MembershipBase, current_user_id: int
    ) -> CompanyMember:
        await self._check_owner_permissions(data.company_id, current_user_id)

        existing = await self.membership_repo.get_by_ids(data.user_id, data.company_id)

        if existing:
            if existing.status == MembershipStatus.INVITED:
                raise InvitationAlreadyExistsError(identifier=existing.id)
            elif existing.status == MembershipStatus.REQUESTED:
                raise BadRequest("User already requested membership")
            elif existing.status == MembershipStatus.ACCEPTED:
                raise BadRequest("User already accepted membership")

        new_invite = CompanyMember(
            user_id=data.user_id,
            company_id=data.company_id,
            status=MembershipStatus.INVITED,
        )
        try:
            result = await self.membership_repo.create(new_invite)
            await self.membership_repo.session.commit()
            return result
        except DBError as e:
            logger.error(
                f"Failed to invite user id={data.user_id} to company id={data.company_id}: {e}",
                exc_info=True,
            )
            await self.membership_repo.rollback()
            raise

    async def get_all(
        self, user_id: int, is_invitation: bool, skip: int = 0, limit: int = 10
    ) -> List[CompanyMember]:
        status = (
            MembershipStatus.INVITED if is_invitation else MembershipStatus.REQUESTED
        )
        return await self.membership_repo.get_by_user_and_status(
            user_id, status=status, skip=skip, limit=limit
        )

    async def get_all_users(
        self,
        owner_id,
        company_id: int,
        is_invitation: bool,
        skip: int = 0,
        limit: int = 10,
    ) -> List[CompanyMember]:
        await self._check_owner_permissions(company_id, owner_id)
        status = (
            MembershipStatus.INVITED if is_invitation else MembershipStatus.REQUESTED
        )
        return await self.membership_repo.get_by_company_and_status(
            company_id, status=status, skip=skip, limit=limit
        )

    async def get_all_members(self, company_id, skip: int = 0, limit: int = 10):
        return await self.membership_repo.get_by_company_and_status(
            company_id, MembershipStatus.ACCEPTED, skip, limit
        )

    async def get_all_admins(self, company_id, skip: int = 0, limit: int = 10):
        return await self.membership_repo.get_by_role(
            company_id, Role.ADMIN, skip, limit
        )

    async def cancel_invitation(
        self, company_id: int, target_user_id: int, current_user_id: int
    ):
        await self._check_owner_permissions(company_id, current_user_id)

        membership = await self.membership_repo.get_by_ids(target_user_id, company_id)

        if not membership:
            raise InvitationNotFoundError
        elif membership.status == MembershipStatus.ACCEPTED:
            raise BadRequest(message="User already accepted membership")
        elif membership.status != MembershipStatus.INVITED:
            raise BadRequest(message="Invitation is not active")

        try:
            await self.membership_repo.delete(membership)
            await self.membership_repo.session.commit()
        except DBError as e:
            logger.error(
                f"Failed to cancel invitation for user id={target_user_id} in company id={company_id}: {e}",
                exc_info=True,
            )
            await self.membership_repo.rollback()
            raise

    async def handle_membership_request(
        self, current_user_id: int, data: MembershipUpdateStatus
    ) -> CompanyMember:
        await self._check_owner_permissions(data.company_id, current_user_id)

        membership = await self.membership_repo.get_by_ids(
            data.user_id, data.company_id
        )

        if not membership:
            raise RequestNotFoundError
        elif membership.status != MembershipStatus.REQUESTED:
            raise BadRequest("Membership request not found")

        if data.status not in (MembershipStatus.ACCEPTED, MembershipStatus.DECLINED):
            raise BadRequest("Status must be accepted or declined")

        try:
            membership.status = data.status
            await self.membership_repo.update(membership)
            await self.membership_repo.session.commit()
            return membership
        except DBError as e:
            logger.error(
                f"Failed to handle membership request of user id={data.user_id}: {e}",
                exc_info=True,
            )
            await self.membership_repo.rollback()
            raise

    async def remove_member(
        self, company_id: int, target_user_id: int, current_user_id: int
    ):
        await self._check_owner_permissions(company_id, current_user_id)

        if target_user_id == current_user_id:
            raise BadRequest(
                message="You cannot remove yourself. Use 'leave' logic or delete company."
            )

        membership = await self.membership_repo.get_by_ids(target_user_id, company_id)

        if not membership or membership.status != MembershipStatus.ACCEPTED:
            raise BadRequest(message="User is not a member of this company")

        try:
            await self.membership_repo.delete(membership)
            await self.membership_repo.session.commit()
        except DBError as e:
            logger.error(
                f"Failed to remove member id={target_user_id} from company id={company_id}: {e}",
                exc_info=True,
            )
            await self.membership_repo.rollback()
            raise

    async def request_membership(
        self, company_id: int, current_user_id: int
    ) -> CompanyMember:
        existing = await self.membership_repo.get_by_ids(current_user_id, company_id)
        if existing:
            if existing.status == MembershipStatus.REQUESTED:
                raise RequestAlreadyExistsError(identifier=existing.id)
            elif existing.status == MembershipStatus.ACCEPTED:
                raise BadRequest(message="You already accepted")
            elif existing.status == MembershipStatus.INVITED:
                raise BadRequest(message="You are already invited")

        new_request = CompanyMember(
            user_id=current_user_id,
            company_id=company_id,
            status=MembershipStatus.REQUESTED,
        )
        try:
            result = await self.membership_repo.create(new_request)
            await self.membership_repo.session.commit()
            return result
        except DBError as e:
            logger.error(
                f"Failed to create membership request for user id={current_user_id} in company id={company_id}: {e}",
                exc_info=True,
            )
            await self.membership_repo.rollback()
            raise

    async def cancel_request(self, company_id: int, current_user_id: int):
        membership = await self.membership_repo.get_by_ids(current_user_id, company_id)
        if not membership or membership.status != MembershipStatus.REQUESTED:
            raise RequestNotFoundError

        try:
            await self.membership_repo.delete(membership)
            await self.membership_repo.session.commit()
        except DBError as e:
            logger.error(
                f"Failed to cancel membership request for user id={current_user_id} in company id={company_id}: {e}",
                exc_info=True,
            )
            await self.membership_repo.rollback()
            raise

    async def respond_to_invitation(
        self, current_user_id: int, data: MembershipUpdateStatus
    ) -> CompanyMember:
        membership = await self.membership_repo.get_by_ids(
            current_user_id, data.company_id
        )
        if not membership:
            raise InvitationNotFoundError(identifier=current_user_id)
        elif membership.status == MembershipStatus.ACCEPTED:
            raise BadRequest(message="You already accepted membership")
        elif membership.status != MembershipStatus.INVITED:
            raise BadRequest(message="You are not invited")

        if data.status not in (MembershipStatus.ACCEPTED, MembershipStatus.DECLINED):
            raise BadRequest("Status must be accepted or declined")

        try:
            membership.status = data.status
            await self.membership_repo.update(membership)
            await self.membership_repo.session.commit()
            return membership
        except DBError as e:
            logger.error(
                f"Failed to respond to invitation for user id={current_user_id} in company id={data.company_id}: {e}",
                exc_info=True,
            )
            await self.membership_repo.rollback()
            raise

    async def leave_company(self, company_id: int, current_user_id: int):
        membership = await self.membership_repo.get_by_ids(current_user_id, company_id)
        if not membership or membership.status != MembershipStatus.ACCEPTED:
            raise BadRequest(message="You are not a member of this company")

        try:
            await self.membership_repo.delete(membership)
            await self.membership_repo.session.commit()
        except DBError as e:
            logger.error(
                f"Failed to process leave for user id={current_user_id} in company id={company_id}: {e}",
                exc_info=True,
            )
            await self.membership_repo.rollback()
            raise

    async def _check_owner_permissions(self, company_id: int, user_id: int):
        company = await self.company_repo.get_by_id(company_id)
        if not company:
            raise CompanyNotFoundError
        if company.owner_id != user_id:
            raise PermissionDeniedError
