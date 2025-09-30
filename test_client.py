import httpx

BASE = "http://127.0.0.1:8000"  # match your server port

# 1. MCP metadata
resp = httpx.get(f"{BASE}/.well-known/mcp.json")
print("Metadata:", resp.text)

# 2. List tools
resp = httpx.get(f"{BASE}/tools")
print("Tools:", resp.text)

# 3. Call show_config
resp = httpx.post(f"{BASE}/tools/show_config", json={})
print("Show Config:", resp.text)


