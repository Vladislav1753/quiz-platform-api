from http import HTTPStatus


def test_health_check(client):
    response = client.get("healthcheck")

    assert response.status_code == HTTPStatus.OK

    assert response.json() == {
        "status_code": HTTPStatus.OK,
        "detail": "ok",
        "result": "working",
    }
