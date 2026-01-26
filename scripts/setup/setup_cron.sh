#!/bin/bash
# setup_cron.sh - Setup cron job for Monday Morning CEO Briefing

VAULT_PATH="/mnt/d/piaic/AI_Employee_Vault"
CRON_TIME="0 8 * * 1"  # Every Monday at 8:00 AM
ENV_FILE="$VAULT_PATH/.env"

echo "🔧 Setting up cron job for CEO Briefing"
echo "   Schedule: Every Monday at 8:00 AM"
echo "   Vault: $VAULT_PATH"
echo ""

# Check if running on WSL
if grep -qi microsoft /proc/version; then
    echo "⚠️  Detected WSL (Windows Subsystem for Linux)"
    echo ""
    echo "WSL cron requires special setup. Two options:"
    echo ""
    echo "Option 1: Use Windows Task Scheduler (Recommended)"
    echo "=========================================="
    echo "1. Open Task Scheduler (taskschd.msc)"
    echo "2. Create Basic Task:"
    echo "   - Name: CEO Briefing"
    echo "   - Trigger: Weekly, Monday, 8:00 AM"
    echo "   - Action: Start a program"
    echo "   - Program: wsl"
    echo "   - Arguments: cd $VAULT_PATH && claude --skill ceo-briefing"
    echo ""
    echo "Option 2: Enable WSL cron service"
    echo "================================="
    echo "Run these commands:"
    echo "  sudo service cron start"
    echo "  sudo update-rc.d cron defaults"
    echo ""
    echo "Then run this script again."
    echo ""

    # Ask user preference
    read -p "Continue with cron setup? (y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Setup cancelled. Use Windows Task Scheduler instead."
        exit 0
    fi
fi

# Check if cron is available
if ! command -v crontab &> /dev/null; then
    echo "❌ Error: crontab not found"
    echo "   Install: sudo apt-get install cron"
    exit 1
fi

# Check if Claude Code is available
if ! command -v claude &> /dev/null; then
    echo "❌ Error: claude command not found"
    echo "   Make sure Claude Code is installed and in PATH"
    exit 1
fi

# Check if .env file exists
if [ ! -f "$ENV_FILE" ]; then
    echo "⚠️  Warning: .env file not found at $ENV_FILE"
    echo "   Creating placeholder .env file..."
    cat > "$ENV_FILE" << 'EOF'
# .env - Environment variables for Personal AI Employee
# NEVER commit this file to git

# Claude/Bonsai API Configuration
# Base URL for Bonsai (free) or Claude (paid) API
ANTHROPIC_BASE_URL="https://go.trybons.ai"

# API Token (Get from your Bonsai/Claude account)
# Replace with your actual API key
ANTHROPIC_AUTH_TOKEN="your_api_token_here"

# Vault Path
VAULT_PATH=/mnt/d/piaic/AI_Employee_Vault

# Processing Mode: "bonsai" (free) or "claude" (paid)
PROCESSING_MODE=bonsai
EOF
    echo "✅ Created .env file. Please update ANTHROPIC_AUTH_TOKEN with your actual API key."
fi

# Load environment variables from .env
echo "📄 Loading environment variables from .env..."
if [ -f "$ENV_FILE" ]; then
    # Export ANTHROPIC_BASE_URL if set in .env
    if grep -q "ANTHROPIC_BASE_URL" "$ENV_FILE"; then
        export ANTHROPIC_BASE_URL=$(grep "^ANTHROPIC_BASE_URL" "$ENV_FILE" | cut -d '=' -f2- | tr -d '"')
        echo "   ✅ ANTHROPIC_BASE_URL loaded"
    fi

    # Export ANTHROPIC_AUTH_TOKEN if set in .env
    if grep -q "ANTHROPIC_AUTH_TOKEN" "$ENV_FILE"; then
        export ANTHROPIC_AUTH_TOKEN=$(grep "^ANTHROPIC_AUTH_TOKEN" "$ENV_FILE" | cut -d '=' -f2- | tr -d '"')
        echo "   ✅ ANTHROPIC_AUTH_TOKEN loaded"
    fi
fi

# Create cron job command with environment variables
CRON_COMMAND="$CRON_TIME cd $VAULT_PATH && . $ENV_FILE >/dev/null 2>&1 && claude --skill ceo-briefing >> $VAULT_PATH/Logs/cron-ceo-briefing.log 2>&1"

# Check if cron job already exists
if crontab -l 2>/dev/null | grep -q "ceo-briefing"; then
    echo "⚠️  CEO Briefing cron job already exists"
    read -p "Replace existing job? (y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Setup cancelled."
        exit 0
    fi

    # Remove existing job
    crontab -l 2>/dev/null | grep -v "ceo-briefing" | crontab -
    echo "✅ Removed existing job"
fi

# Add new cron job
(crontab -l 2>/dev/null; echo "$CRON_COMMAND") | crontab -

echo "✅ Cron job created successfully!"
echo ""
echo "📅 Schedule: Every Monday at 8:00 AM"
echo "📁 Output: $VAULT_PATH/Logs/cron-ceo-briefing.log"
echo ""
echo "To verify:"
echo "  crontab -l"
echo ""
echo "To test manually:"
echo "  cd $VAULT_PATH && claude --skill ceo-briefing"
echo ""
echo "To remove:"
echo "  crontab -e  # Then delete the ceo-briefing line"
echo ""

# Verify cron service is running
if systemctl is-active --quiet cron 2>/dev/null; then
    echo "✅ Cron service is running"
elif service cron status &>/dev/null; then
    echo "✅ Cron service is running"
else
    echo "⚠️  Warning: Cron service may not be running"
    echo "   Start with: sudo service cron start"
fi

echo ""
echo "🎉 Setup complete!"
