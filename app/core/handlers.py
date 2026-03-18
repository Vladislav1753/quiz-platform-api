import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from http import HTTPStatus
from sqlalchemy.exc import SQLAlchemyError

from app.core.exceptions import ObjectNotFoundError, ConflictError, DBError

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
