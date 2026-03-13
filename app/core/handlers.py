import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from http import HTTPStatus
from sqlalchemy.exc import SQLAlchemyError

from app.core.exceptions import UserNotFoundError, UserAlreadyExistsError

logger = logging.getLogger(__name__)


def setup_exception_handlers(app: FastAPI):
    @app.exception_handler(UserNotFoundError)
    async def user_not_found_handler(request: Request, exc: UserNotFoundError):
        logger.error(str(exc))
        return JSONResponse(
            status_code=HTTPStatus.NOT_FOUND,
            content={"detail": "User not found"},
        )

    @app.exception_handler(UserAlreadyExistsError)
    async def user_already_exists_handler(
        request: Request, exc: UserAlreadyExistsError
    ):
        logger.error(str(exc))

        return JSONResponse(
            status_code=HTTPStatus.CONFLICT,
            content={"detail": str(exc)},
        )

    @app.exception_handler(SQLAlchemyError)
    async def db_exception_handler(request: Request, exc: SQLAlchemyError):
        logger.error(f"Database error: {exc}")

        return JSONResponse(
            {"detail": "Error with the database"},
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
        )
