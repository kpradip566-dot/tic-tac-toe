import requests

from .config import Config


class GraphClient:
    """Thin wrapper around Microsoft Graph REST API."""

    def __init__(self, token: str, config: Config):
        self._session = requests.Session()
        self._session.headers.update({
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        })
        self._base = config.graph_base
        self._config = config

    def _url(self, path: str) -> str:
        return f"{self._base}{path}"

    def get(self, path: str, params: dict | None = None) -> dict:
        resp = self._session.get(self._url(path), params=params)
        resp.raise_for_status()
        return resp.json()

    def post(self, path: str, json: dict | None = None) -> dict:
        resp = self._session.post(self._url(path), json=json)
        resp.raise_for_status()
        return resp.json()

    def patch(self, path: str, json: dict | None = None) -> dict:
        resp = self._session.patch(self._url(path), json=json)
        resp.raise_for_status()
        return resp.json()
