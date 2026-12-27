from typing import Any

import httpx


class SocrataClient:
    URL = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"

    def __init__(self, http: httpx.Client, app_token: str | None = None) -> None:
        self.http = http
        self.app_token = app_token

    def fetch_page(
        self, *, where: str | None, order: str, limit: int, offset: int
    ) -> list[dict[str, Any]]:
        """Fetch one page, using anonymous access when no token is set."""
        params: dict[str, str | int] = {
            "$order": order,
            "$limit": limit,
            "$offset": offset,
        }

        if where is not None:
            params["$where"] = where

        headers = {"X-App-Token": self.app_token} if self.app_token else {}
        response = self.http.get(self.URL, params=params, headers=headers)

        response.raise_for_status()
        return response.json()
