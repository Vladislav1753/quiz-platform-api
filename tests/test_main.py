from http import HTTPStatus
import pytest


@pytest.mark.anyio
async def test_health_check(client):
    response = await client.get("healthcheck")

    assert response.status_code == HTTPStatus.OK

    assert response.json() == {
        "status_code": HTTPStatus.OK,
        "detail": "ok",
        "result": "working",
    }
