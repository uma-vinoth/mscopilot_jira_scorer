from mcp.server.fastmcp import FastMCP

# Create MCP instance
mcp = FastMCP(
    "Minimal MCP Server",
    instructions="Test MCP tools registration",
)

# ---------------- Tools (top-level!) ----------------
@mcp.tool()
async def hello(ctx):
    return {"message": "Hello from MCP"}

@mcp.tool()
async def add(ctx, a: int, b: int):
    return {"result": a + b}

# ---------------- Run server ----------------
if __name__ == "__main__":
    # Use streamable-http transport (required for Inspector)
    mcp.run(transport="streamable-http")
