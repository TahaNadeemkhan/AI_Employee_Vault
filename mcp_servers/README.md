# MCP Servers

Model Context Protocol (MCP) servers for AI Employee to interact with external systems.

## Overview

MCP servers provide tools that Claude Code can use to perform actions like sending emails, making payments, or updating external systems. All servers follow the **stateless FastMCP pattern** as required for Silver Tier.

## Available Servers

### Email Server (`email_server.py`)

Sends emails via SMTP with audit logging.

**Tools:**
- `send_email` - Send basic email
- `send_email_with_attachment` - Send email with file attachment
- `get_email_audit_log` - View email sending history

**Configuration:**

Add to your `.env` file:
```bash
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password  # Gmail: Create at https://myaccount.google.com/apppasswords
FROM_EMAIL=your_email@gmail.com
```

**Usage:**

1. **Configure Claude Code MCP:**

Create or edit `~/.config/claude-code/mcp.json`:

```json
{
  "mcpServers": {
    "email": {
      "command": "python",
      "args": ["/mnt/d/piaic/AI_Employee_Vault/mcp_servers/email_server.py"],
      "env": {
        "VAULT_PATH": "/mnt/d/piaic/AI_Employee_Vault"
      }
    }
  }
}
```

2. **Test MCP Server:**

```bash
# Standalone test
python mcp_servers/email_server.py

# Test email sending
claude --ask "Send a test email to test@example.com with subject 'Test' and body 'Hello World'"
```

3. **View Audit Log:**

```bash
# All sent emails are logged
cat Logs/email_audit.jsonl
```

## Development

### Adding New MCP Servers

Follow the **stateless FastMCP pattern**:

```python
from mcp.server.fastmcp import FastMCP

# 1. Initialize with stateless=True
mcp = FastMCP("Server Name", stateless_http=True)

# 2. Define tools with explicit names
@mcp.tool(
    name="action_name",
    description="Clear description with trigger words"
)
def action_name(param: str) -> dict:
    """
    Action description.

    Args:
        param: Parameter description

    Returns:
        dict with result
    """
    # Store state in database, not memory
    # Return result dictionary
    return {"success": True, "message": "Done"}

# 3. Export for HTTP
mcp_app = mcp.streamable_http_app()
```

### Best Practices

✅ **DO:**
- Use `FastMCP(stateless_http=True)`
- Store state in database or files
- Use verb_noun naming (send_email, create_task)
- Include clear descriptions with trigger words
- Log all actions for audit trail
- Handle errors gracefully
- Return structured dict responses

❌ **DON'T:**
- Use global variables for state
- Store data in server memory
- Use `stdio_server()` (old pattern)
- Skip error handling
- Forget to log actions

## Security

### Credential Management

- **NEVER** commit credentials to git
- Use `.env` file for sensitive data
- Rotate passwords regularly
- Use app-specific passwords (Gmail, etc.)
- Store `.env` outside version control

### Audit Logging

All MCP servers log actions to `Logs/` directory:

```bash
# View email audit log
tail -f Logs/email_audit.jsonl

# Parse with jq
cat Logs/email_audit.jsonl | jq '.'
```

## Troubleshooting

### Email Server Issues

**Problem:** "SMTP authentication failed"

**Solution:**
1. For Gmail, use App Password (not regular password)
2. Go to https://myaccount.google.com/apppasswords
3. Generate new app password
4. Update `SMTP_PASSWORD` in `.env`

**Problem:** "SMTP credentials not configured"

**Solution:**
Check `.env` file has all required variables:
- `SMTP_SERVER`
- `SMTP_PORT`
- `SMTP_USER`
- `SMTP_PASSWORD`
- `FROM_EMAIL`

### MCP Server Not Found

**Problem:** Claude Code can't find MCP server

**Solution:**
1. Check `~/.config/claude-code/mcp.json` exists
2. Verify paths are absolute (not relative)
3. Restart Claude Code: `claude --restart-mcp`

### Permission Errors

**Problem:** Can't write to audit log

**Solution:**
```bash
# Create Logs directory
mkdir -p Logs

# Check permissions
ls -la Logs/
```

## Testing

### Manual Testing

```bash
# Start email server
python mcp_servers/email_server.py

# In another terminal, test with Claude Code
claude --ask "Send me a test email"
```

### Integration Testing

```bash
# Test all MCP servers
python -m pytest tests/mcp/

# Test specific server
python -m pytest tests/mcp/test_email_server.py
```

## Architecture

```
AI Employee
    ↓
Claude Code (Reasoning)
    ↓
MCP Protocol
    ↓
MCP Servers (Actions)
    ↓
External Systems (Email, APIs, etc.)
```

**Flow:**
1. User/Watcher creates task in `/Needs_Action/`
2. Claude Code processes with Agent Skills
3. Claude decides action needed (send email, etc.)
4. Claude calls MCP tool (send_email)
5. MCP server executes action
6. Result logged and returned
7. Claude updates `/Done/` and dashboard

## Silver Tier Requirements

✅ **Requirements Met:**
- ✅ One working MCP server (Email)
- ✅ Stateless FastMCP pattern
- ✅ HTTP/ASGI export with `streamable_http_app()`
- ✅ Database/file storage (not memory)
- ✅ Comprehensive audit logging
- ✅ Error handling and validation
- ✅ Environment variable configuration

---

*Part of Silver Tier implementation - demonstrates AI Employee can take real-world actions.*
