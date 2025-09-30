import os
import base64
import asyncio
from typing import Optional, List

import httpx
from dotenv import load_dotenv

from mcp.server.fastmcp import FastMCP, Context
from mcp.server.session import ServerSession

# Load .env
load_dotenv()

JIRA_BASE = os.getenv("JIRA_BASE_URL")  # e.g. https://acme.atlassian.net
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_TOKEN = os.getenv("JIRA_API_TOKEN")

if not (JIRA_BASE and JIRA_EMAIL and JIRA_TOKEN):
    raise RuntimeError("Set JIRA_BASE_URL, JIRA_EMAIL and JIRA_API_TOKEN in .env")


# ----------------- Lifespan context -----------------
class AppContext:
    def __init__(self, client: httpx.AsyncClient, field_map: dict):
        self.jira = client
        self.field_map = field_map


async def app_lifespan(server: FastMCP):
    # prepare httpx AsyncClient with Basic auth
    auth_header = base64.b64encode(f"{JIRA_EMAIL}:{JIRA_TOKEN}".encode()).decode()
    headers = {"Authorization": f"Basic {auth_header}", "Accept": "application/json"}
    client = httpx.AsyncClient(base_url=JIRA_BASE, headers=headers, timeout=30.0)
    yield {}
    
    # preload field map
    try:
        r = await client.get("/rest/api/3/field")
        r.raise_for_status()
        fields = r.json()
        field_map = {f["id"]: f["name"] for f in fields}
    except Exception:
        field_map = {}

    ctx = AppContext(client=client, field_map=field_map)
    try:
        yield ctx
    finally:
        await client.aclose()


# ----------------- FastMCP server -----------------
mcp = FastMCP(
    "Jira MCP Server",
    instructions="Expose Jira issue fields by JIRA key",
    lifespan=app_lifespan,
)

# Tools must be defined AFTER FastMCP instance
@mcp.tool()
async def show_config(ctx):
    return {"jira_base": JIRA_BASE, "email": JIRA_EMAIL}


@mcp.tool()
async def list_jira_fields(ctx: Context[ServerSession, AppContext]) -> dict:
    return ctx.request_context.lifespan_context.field_map


@mcp.tool()
async def get_issue(
    issue_key: str,
    fields: Optional[List[str]] = None,
    ctx: Context[ServerSession, AppContext] = None,
) -> dict:
    client = ctx.request_context.lifespan_context.jira
    params = {}
    if fields:
        params["fields"] = ",".join(fields)

    resp = await client.get(f"/rest/api/3/issue/{issue_key}", params=params)
    if resp.status_code == 404:
        return {"error": "issue_not_found", "issue_key": issue_key}
    resp.raise_for_status()
    data = resp.json()

    raw_fields = data.get("fields", {})
    field_map = ctx.request_context.lifespan_context.field_map or {}

    mapped = {field_map.get(k, k): v for k, v in raw_fields.items()}

    return {"issueKey": data.get("key"), "summary": raw_fields.get("summary"), "fields": mapped}


# ----------------- Run server -----------------
if __name__ == "__main__":
    # Do NOT pass host/port; MCP uses environment variable
    # Default port is 8000
    mcp.run(transport="streamable-http")
