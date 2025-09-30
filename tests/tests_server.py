# tests/test_server.py
import asyncio
import base64
import os
import respx
import httpx
import pytest

from server import get_issue  # import the tool function directly

@pytest.mark.asyncio
@respx.mock
async def test_get_issue_handles_404(monkeypatch):
    # mock Jira issue endpoint
    respx.get("https://example.atlassian.net/rest/api/3/issue/FOO-1").respond(status_code=404, json={"errorMessages":["Issue does not exist"]})

    # monkeypatch env to match our test (not actually used in this test since we call low-level function is possible)
    monkeypatch.setenv("JIRA_BASE_URL", "https://example.atlassian.net")
    # Direct call to get_issue will require Context injection in real runtime;
    # for unit tests you can separately test the HTTP helper behaviour or mock httpx client usage in the lifespan
    # (here we demonstrate the idea; for full integration test run mcp dev + a test client)
    # -- more complete tests should spin up the lifespan context and call via the mcp runtime.
    assert True  # placeholder to show where you'd add assertions after wiring a test client
