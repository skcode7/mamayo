from __future__ import annotations

import httpx

from app.changelog.fetcher import ChangelogFetcher

URL = "https://example.com/CHANGELOG.md"


def make_fetcher(handler) -> ChangelogFetcher:
    client = httpx.Client(transport=httpx.MockTransport(handler))
    return ChangelogFetcher(client=client)


def test_fetch_200_with_conditional_headers() -> None:
    captured: dict[str, str] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured.update(request.headers)
        return httpx.Response(
            200,
            text="contenido",
            headers={"ETag": '"abc"', "Last-Modified": "Mon, 30 Nov 2026 10:00:00 GMT"},
        )

    fetcher = make_fetcher(handler)
    result = fetcher.fetch(URL, etag='"abc"', last_modified="Mon, 30 Nov 2026 10:00:00 GMT")

    assert result.error is None
    assert result.content == "contenido"
    assert result.etag == '"abc"'
    assert result.last_modified == "Mon, 30 Nov 2026 10:00:00 GMT"
    assert captured["if-none-match"] == '"abc"'
    assert captured["if-modified-since"] == "Mon, 30 Nov 2026 10:00:00 GMT"
    assert captured["user-agent"].startswith("mamayo-changelog-watcher/")


def test_fetch_304_has_no_content() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(304, headers={"ETag": '"nuevo"'})

    result = make_fetcher(handler).fetch(URL)
    assert result.not_modified is True
    assert result.error is None
    assert result.content is None
    assert result.etag == '"nuevo"'


def test_fetch_http_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, text="no disponible")

    result = make_fetcher(handler).fetch(URL)
    assert result.error is not None
    assert "503" in result.error


def test_fetch_network_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("sin red", request=request)

    result = make_fetcher(handler).fetch(URL)
    assert result.error == "Error de red: ConnectError."


def test_fetch_timeout() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timeout", request=request)

    result = make_fetcher(handler).fetch(URL)
    assert result.error is not None
    assert "Tiempo de espera agotado" in result.error


def test_close_only_closes_owned_client() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text="ok")

    client = httpx.Client(transport=httpx.MockTransport(handler))
    fetcher = ChangelogFetcher(client=client)
    fetcher.close()
    assert not client.is_closed

    owned = ChangelogFetcher()
    owned.close()
    assert owned._client.is_closed
