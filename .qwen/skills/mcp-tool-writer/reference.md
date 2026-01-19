# MCP Implementation Reference

This document contains the strict code templates and API references for creating Stateless MCP Servers using FastMCP.

## ✅ The Correct "Stateless" Template

Always use this structure. Note the `stateless_http=True` and Database Session usage.

```python
from mcp.server.fastmcp import FastMCP
from sqlmodel import Session, select
from database import engine, ResourceModel # Generic imports

# 1. Initialize Stateless Server
mcp = FastMCP("App Name MCP", stateless_http=True)

# 2. Define Tool with Explicit Name & Description
@mcp.tool(
    name="create_resource",
    description="Create a new resource. Use when user wants to add, create, or store an item."
)
def create_resource(name: str, data: str) -> dict:
    """
    Add resource to database (NOT server memory).
    Args:
        name: Name of the resource
        data: Content data
    """
    # 3. DB Interaction (No Memory State)
    with Session(engine) as session:
        item = ResourceModel(name=name, data=data)
        session.add(item)
        session.commit()
        session.refresh(item)
        return {"id": item.id, "status": "created"}

# 4. Export for ASGI/HTTP
mcp_app = mcp.streamable_http_app()
```

## ❌ Anti-Patterns (DO NOT USE)

| Anti-Pattern | Why it is wrong |
|--------------|-----------------|
| `Server("name")` | This is the old stateful pattern. Use `FastMCP`. |
| `global_list = []` | Memory resets on server restart. Use Database. |
| `@mcp.tool()` (no args) | Tool names must be explicit for clarity. |
| `stdio_server()` | Phase 3 requires HTTP scaling. Use `streamable_http_app()`. |

## Naming Conventions
- **Tools:** Use `verb_noun` (e.g., `add_todo`, `search_users`).
- **Descriptions:** Must include **Trigger Words** (e.g., "Use when user wants to...").
