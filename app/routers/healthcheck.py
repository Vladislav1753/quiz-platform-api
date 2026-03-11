from fastapi import APIRouter
from http import HTTPStatus

health_router = APIRouter(prefix="/healthcheck", tags=["healthcheck"])


@health_router.get("")
def health_check():
    return {"status_code": HTTPStatus.OK, "detail": "ok", "result": "working"}
