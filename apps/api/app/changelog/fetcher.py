from __future__ import annotations

from dataclasses import dataclass

import httpx

USER_AGENT = "mamayo-changelog-watcher/0.1"
DEFAULT_TIMEOUT = 20.0


@dataclass(frozen=True)
class FetchResult:
    status_code: int | None = None
    content: str | None = None
    etag: str | None = None
    last_modified: str | None = None
    not_modified: bool = False
    error: str | None = None


class ChangelogFetcher:
    def __init__(
        self,
        client: httpx.Client | None = None,
        *,
        timeout: float = DEFAULT_TIMEOUT,
        user_agent: str = USER_AGENT,
    ) -> None:
        self.timeout = timeout
        self.user_agent = user_agent
        self._owns_client = client is None
        self._client = client or httpx.Client(
            timeout=timeout, follow_redirects=True
        )

    def fetch(
        self,
        url: str,
        *,
        etag: str | None = None,
        last_modified: str | None = None,
    ) -> FetchResult:
        headers = {"User-Agent": self.user_agent}
        if etag:
            headers["If-None-Match"] = etag
        if last_modified:
            headers["If-Modified-Since"] = last_modified

        try:
            response = self._client.get(url, headers=headers, timeout=self.timeout)
        except httpx.TimeoutException:
            return FetchResult(error=f"Tiempo de espera agotado ({self.timeout:g} s).")
        except httpx.HTTPError as exc:
            return FetchResult(error=f"Error de red: {type(exc).__name__}.")

        etag_value = response.headers.get("etag")
        last_modified_value = response.headers.get("last-modified")
        if response.status_code == 304:
            return FetchResult(
                status_code=304,
                etag=etag_value,
                last_modified=last_modified_value,
                not_modified=True,
            )
        if response.status_code >= 400:
            detail = f"HTTP {response.status_code}"
            if response.reason_phrase:
                detail += f" {response.reason_phrase}"
            return FetchResult(
                status_code=response.status_code,
                etag=etag_value,
                last_modified=last_modified_value,
                error=detail,
            )
        return FetchResult(
            status_code=response.status_code,
            content=response.text,
            etag=etag_value,
            last_modified=last_modified_value,
        )

    def close(self) -> None:
        if self._owns_client:
            self._client.close()
