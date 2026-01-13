---
name: process-tasks
description: Process markdown files from Needs_Action folder, create summaries, update dashboard with counts and activity, generate logs, and move completed files to Done folder. Use when processing pending tasks, checking needs action, or handling inbox items.
user-invocable: true
---

# Process Tasks

Automatically process pending action items in the AI Employee vault.

## Instructions

### Step 1: Discover Pending Files
Use Glob tool to find all markdown files in Needs_Action folder:
```
pattern: "Needs_Action/*.md"
```

If no files found, report "No pending tasks" and exit.

### Step 2: Process Each File
For each file discovered:

1. **Read Content**: Use Read tool to read the file
2. **Analyze**: Determine:
   - What type of item is it? (email, invoice request, message, etc.)
   - What's the main request or content?
3. **Summarize**: Create a brief 1-2 sentence summary
4. **Complete Checklist**: Use the Edit tool to update the file content, changing all empty checkboxes `[ ]` to checked `[x]` under the "Suggested Actions" section.

### Step 3: Update Dashboard
Use Read tool to get current dashboard.md content, then use Edit tool to update it:

- Update **Pending Tasks** count (subtract processed files)
- Add entry to **Recent Activity** section with format:
  ```
  - [YYYY-MM-DD HH:MM] Processed: filename - summary
  ```
- Update **Last Updated** timestamp

### Step 4: Create Log Entry
Use current date to create or append to `/Logs/YYYY-MM-DD.md`:

```markdown
## HH:MM:SS - Task Processed

**File:** filename.md
**Summary:** [your summary]
**Action:** Moved to Done
**Status:** ✅ Completed
```

Use Write tool if log file doesn't exist, or Edit tool to append if it does.

### Step 5: Move File to Done
Use Bash tool to move the file:
```bash
mv Needs_Action/filename.md Done/filename.md
```

Verify the move was successful.

### Step 6: Report Results
After processing all files, provide summary:
```
✅ Tasks Processed: [count]
📊 Dashboard Updated
📝 Logs Created: Logs/YYYY-MM-DD.md
📁 Files Moved to Done

Processed:
- filename1.md: [summary]
- filename2.md: [summary]
```

## Example Workflow

**Scenario**: User has `client_request.md` in Needs_Action with content:
```markdown
# Client Email
Client A needs invoice for January services.
```

**Execution**:
1. Glob finds: `Needs_Action/client_request.md`
2. Read content: "Client A needs invoice for January services"
3. Summary: "Invoice request from Client A for January"
4. Update dashboard:
   - Pending Tasks: 1 → 0
   - Recent Activity: "- [2026-01-11 14:30] Processed: client_request.md - Invoice request from Client A"
5. Create log in `Logs/2026-01-11.md`
6. Move: `mv Needs_Action/client_request.md Done/client_request.md`
7. Report: "✅ Processed 1 task"

## Safety Rules
- Never delete files, only move them
- Always create logs before moving files
- If a file can't be read, skip it and note in report
- If dashboard update fails, continue but report the error
- If file move fails, keep in Needs_Action and alert user

## Tools Required
- **Glob**: Find .md files in Needs_Action
- **Read**: Read file contents and dashboard
- **Edit**: Update dashboard.md and append to logs
- **Write**: Create new log files if needed
- **Bash**: Move files between folders

## Success Criteria
- All .md files in Needs_Action are processed
- Dashboard shows accurate pending count
- Each processed file has a log entry
- Files successfully moved to Done
- Clear summary report provided
