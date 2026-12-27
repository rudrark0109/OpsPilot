import httpx
import pytest

from opspilot.clients.socrata import SocrataClient


@pytest.mark.parametrize("where", [None, "agency = 'NYPD'"])
def test_fetch_page(where: str | None) -> None:
    def respond(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/resource/erm2-nwe9.json"
        assert request.headers["X-App-Token"] == "test-token"
        assert request.url.params["$order"] == "unique_key ASC"
        assert request.url.params["$limit"] == "10"
        assert request.url.params["$offset"] == "20"
        assert request.url.params.get("$where") == where
        return httpx.Response(200, json=[{"unique_key": "123"}])

    with httpx.Client(transport=httpx.MockTransport(respond)) as http:
        client = SocrataClient(http, app_token="test-token")
        rows = client.fetch_page(
            where=where, order="unique_key ASC", limit=10, offset=20
        )

    assert rows == [{"unique_key": "123"}]


def test_anonymous_fetch() -> None:
    def respond(request: httpx.Request) -> httpx.Response:
        assert "X-App-Token" not in request.headers
        return httpx.Response(200, json=[])

    with httpx.Client(transport=httpx.MockTransport(respond)) as http:
        client = SocrataClient(http)
        assert client.fetch_page(where=None, order="unique_key ASC", limit=10, offset=0) == []
