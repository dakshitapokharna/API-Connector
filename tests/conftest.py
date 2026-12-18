"""Shared fake internet for tests: no test can reach a real API."""

import dotenv
import httpx
import pytest

# Tests must never read your real secrets from .env.
dotenv.load_dotenv = lambda *args, **kwargs: False


class MockAPI:
    """Answers httpx requests with fake responses and remembers each request."""

    def __init__(self):
        self.routes = {}
        self.requests = []

    def add(self, method, url, status=200, json=None):
        """Set the fake response for a method and URL (without the ?query part)."""
        self.routes[(method, url)] = (status, json)

    def handle(self, request):
        self.requests.append(request)
        key = (request.method, str(request.url.copy_with(query=None)))
        if key not in self.routes:
            raise AssertionError(f"Unexpected request: {key[0]} {key[1]}")
        status, body = self.routes[key]
        return httpx.Response(status, json=body)

    def sent(self, method):
        return [r for r in self.requests if r.method == method]


@pytest.fixture(autouse=True)
def mock_api(monkeypatch):
    api = MockAPI()
    monkeypatch.setattr(
        httpx.HTTPTransport, "handle_request", lambda transport, request: api.handle(request)
    )
    return api
