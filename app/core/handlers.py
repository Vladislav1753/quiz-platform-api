import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from http import HTTPStatus
from sqlalchemy.exc import SQLAlchemyError

from app.core.exceptions import ObjectNotFoundError, ConflictError, DBError, AuthError, PermissionDeniedError

logger = logging.getLogger(__name__)


def setup_exception_handlers(app: FastAPI):
    @app.exception_handler(ObjectNotFoundError)
    async def object_not_found_handler(request: Request, exc: ObjectNotFoundError):
        logger.error(str(exc))
        return JSONResponse(
            status_code=HTTPStatus.NOT_FOUND,
            content={"detail": exc.message},
        )

    @app.exception_handler(ConflictError)
    async def conflict_error_handler(request: Request, exc: ConflictError):
        logger.error(str(exc))

        return JSONResponse(
            status_code=HTTPStatus.CONFLICT,
            content={"detail": exc.message},
        )

    @app.exception_handler(DBError)
    async def db_exception_handler(request: Request, exc: DBError):
        logger.error(f"Database error: {exc.message}")

        return JSONResponse(
            {"detail": "Error with the database"},
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
        )

    @app.exception_handler(AuthError)
    async def auth_exception_handler(request: Request, exc: AuthError):
        logger.warning(f"Auth error: {exc.message}")
        return JSONResponse(
            status_code=HTTPStatus.UNAUTHORIZED,
            content={"detail": exc.message},
            headers={"WWW-Authenticate": "Bearer"},
        )

    @app.exception_handler(PermissionDeniedError)
    async def permission_denied_error_handler(
        request: Request, exc: PermissionDeniedError
    ):
        logger.error(exc)
        return JSONResponse(
            status_code=HTTPStatus.FORBIDDEN,
            content={"detail": "Permission denied"},
        )
