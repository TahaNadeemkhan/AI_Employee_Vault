#!/bin/bash
# scripts/ralph-loop.sh
# Usage: ./ralph-loop.sh "Your Prompt" "COMPLETION_STRING" [optional_file_to_watch]

PROMPT="$1"
PROMISE="$2"
FILE_TO_WATCH="$3"
MAX_RETRIES=10
ITERATION=1

echo "🔄 Starting Ralph Wiggum Loop..."
echo "🎯 Objective: $PROMPT"
echo "🔍 Promise: $PROMISE"

if [ ! -z "$FILE_TO_WATCH" ]; then
    echo "📂 Watching file: $FILE_TO_WATCH"
fi

while [ $ITERATION -le $MAX_RETRIES ]; do
    echo "----------------------------------------"
    echo "🔄 Iteration $ITERATION / $MAX_RETRIES"
    
    # Run Claude (assuming 'claude' is in PATH)
    # We capture output to check for promise
    # NOTE: In a real interactive shell, capturing stdout might hide the TUI.
    # For now, we assume we want to see output and grep it.
    # We use 'script' command to capture output while preserving TUI if possible, 
    # but for simple automation, redirecting is safer.
    
    # Check if we are in "Mock Mode" (for testing the loop itself)
    if [ "$MOCK_RALPH" == "true" ]; then
        echo "🤖 [MOCK] Running Claude..."
        echo "Output: $PROMISE" > last_run.log
    else
        # Real execution
        # We append a specific instruction to output the promise
        FULL_PROMPT="$PROMPT. If you have fully completed the task and verified it, output the string '$PROMISE'. Otherwise, explain what is left."

        # Determine command based on LLM_PROVIDER environment variable
        # This enables hot-swapping between Claude, Gemini, Qwen (FR-003)
        LLM_PROVIDER=${LLM_PROVIDER:-claude}

        case "$LLM_PROVIDER" in
            gemini)
                if command -v gemini &> /dev/null; then
                    CMD="gemini"
                elif [ -f "scripts/gemini_wrapper.py" ]; then
                    CMD="python3 scripts/gemini_wrapper.py"
                else
                    echo "❌ Gemini CLI not found. Set LLM_PROVIDER=claude or install Gemini CLI."
                    exit 1
                fi
                ;;
            qwen)
                if command -v qwen &> /dev/null; then
                    CMD="qwen"
                else
                    echo "❌ Qwen CLI not found. Set LLM_PROVIDER=claude or install Qwen CLI."
                    exit 1
                fi
                ;;
            claude|*)
                # Default to Claude
                if command -v claude &> /dev/null; then
                    CMD="claude"
                elif command -v anthropic &> /dev/null; then
                    CMD="anthropic"
                else
                    echo "❌ Claude CLI not found in PATH."
                    exit 1
                fi
                ;;
        esac

        echo "🤖 Using LLM Provider: $LLM_PROVIDER (command: $CMD)"

        # Execute
        $CMD "$FULL_PROMPT" > last_run.log 2>&1
        cat last_run.log # Show output to user
    fi

    # Check for Promise
    if grep -q "$PROMISE" last_run.log; then
        echo "✅ Completion Promise '$PROMISE' found!"
        exit 0
    fi

    # Check for File Movement (Gold Tier Requirement)
    if [ ! -z "$FILE_TO_WATCH" ]; then
        if [ ! -f "$FILE_TO_WATCH" ]; then
            echo "✅ File '$FILE_TO_WATCH' no longer exists (moved to Done?). Loop Complete."
            exit 0
        fi
    fi

    echo "⚠️  Task not confirmed. Re-injecting prompt..."
    ITERATION=$((ITERATION+1))
    sleep 2
done

echo "❌ Max iterations reached. Task failed or stuck."
exit 1
