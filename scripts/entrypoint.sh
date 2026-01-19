#!/bin/bash
# Bronze Tier - Container Entrypoint Script
# Initializes the AI Employee runtime

set -e

echo "🚀 Starting AI Employee (Bronze Tier - CLI-Agent Runtime)"
echo "=================================================="

# Verify required environment variables
if [ -z "$VAULT_PATH" ]; then
    echo "❌ Error: VAULT_PATH environment variable not set"
    exit 1
fi

if [ -z "$LLM_PROVIDER" ]; then
    echo "⚠️  Warning: LLM_PROVIDER not set, defaulting to 'claude'"
    export LLM_PROVIDER=claude
fi

echo "📂 Vault Path: $VAULT_PATH"
echo "🤖 LLM Provider: $LLM_PROVIDER"
echo "📊 Log Level: ${LOG_LEVEL:-INFO}"

# Verify vault directories exist
echo ""
echo "🔍 Verifying vault structure..."
for dir in Inbox Needs_Action Plans Pending_Approval Approved Done Errors Logs; do
    if [ ! -d "$VAULT_PATH/$dir" ]; then
        echo "  Creating $VAULT_PATH/$dir"
        mkdir -p "$VAULT_PATH/$dir"
    else
        echo "  ✅ $VAULT_PATH/$dir exists"
    fi
done

# Verify CLI availability based on provider
echo ""
echo "🔍 Verifying CLI tools..."
case "$LLM_PROVIDER" in
    claude)
        if command -v claude &> /dev/null; then
            echo "  ✅ Claude CLI found: $(claude --version 2>&1 | head -1 || echo 'version unknown')"
        else
            echo "  ❌ Warning: Claude CLI not found in PATH"
            echo "  Make sure @anthropic/claude-code is installed globally"
        fi
        ;;
    gemini)
        if command -v gemini &> /dev/null; then
            echo "  ✅ Gemini CLI found"
        else
            echo "  ⚠️  Gemini CLI not found, will use Python wrapper if available"
        fi
        ;;
    qwen)
        if command -v qwen &> /dev/null; then
            echo "  ✅ Qwen CLI found"
        else
            echo "  ❌ Warning: Qwen CLI not found in PATH"
        fi
        ;;
    *)
        echo "  ⚠️  Unknown LLM_PROVIDER: $LLM_PROVIDER"
        ;;
esac

# Verify PM2 is available
if ! command -v pm2 &> /dev/null; then
    echo "❌ Error: PM2 not found in PATH"
    exit 1
fi
echo "  ✅ PM2 found: $(pm2 --version)"

# Verify Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python3 not found in PATH"
    exit 1
fi
echo "  ✅ Python found: $(python3 --version)"

# Check if authentication configs are mounted
echo ""
echo "🔐 Checking authentication..."
if [ -d "/root/.config" ]; then
    echo "  ✅ Auth configs mounted at /root/.config"
else
    echo "  ⚠️  Warning: /root/.config not mounted"
    echo "  CLIs may require re-authentication"
fi

# Display skills directory info
echo ""
echo "🧠 Checking Agent Skills..."
if [ -d "/app/.claude/skills" ]; then
    SKILL_COUNT=$(ls -1 /app/.claude/skills | wc -l)
    echo "  ✅ Found $SKILL_COUNT skills in .claude/skills/"
    ls -1 /app/.claude/skills | sed 's/^/    - /'
else
    echo "  ⚠️  No skills directory found at /app/.claude/skills/"
fi

echo ""
echo "=================================================="
echo "✅ Initialization complete!"
echo "🎯 Starting PM2 process manager..."
echo ""

# Execute the main command (passed as arguments to this script)
# Typically: pm2-runtime config/ecosystem.config.js
exec "$@"
