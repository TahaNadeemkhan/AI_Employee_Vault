---
name: ceo-briefing
description: Generate comprehensive Monday Morning CEO Briefing analyzing business metrics, completed tasks, revenue tracking, bottlenecks, and proactive suggestions. Use for weekly executive summaries, strategic planning, or performance reviews.
user-invocable: true
---

# CEO Briefing Generator

Generate a data-driven weekly executive briefing analyzing business performance, completed work, bottlenecks, and strategic recommendations.

## Instructions

### Step 1: Gather Business Context
Read Business_Goals.md to extract:
- Current revenue targets and MTD progress
- Key performance metrics and alert thresholds
- Active projects and priorities
- Risk factors and success criteria

```
Use Read tool on: Business_Goals.md
```

### Step 2: Analyze Completed Work
Find all completed tasks from the past 7 days:

```
Use Glob: "Done/*.md"
```

For each file:
- Read content to understand task type and impact
- Categorize: client work, internal projects, automation, other
- Note business value (revenue-generating, efficiency, client satisfaction)

Calculate:
- Total tasks completed
- Task completion rate vs 90% target
- Client-facing vs internal task ratio

### Step 3: Review System Activity
Find recent structured log files:

```
Use Glob: "Logs/2026-01-*.json"
```

Analyze JSON records for:
- Action patterns and success/failure results
- Error rates in "action_type": "execution_error"
- Approval patterns (approved vs rejected)
- System activity based on timestamps

### Step 4: Check Current Status
Identify pending and blocked items:

```
Use Glob: "Needs_Action/*.md"
Use Glob: "Pending_Approval/*.md"
```

Count:
- Items awaiting processing
- Items requiring human approval
- Tasks stuck > 48 hours (bottleneck indicator)
- Unprocessed audit items in JSON logs

### Step 5: Calculate Financial Metrics

**🔥 GOLD TIER: Use Finance Manager Integration**

Run the Finance Manager to get real accounting data from Bank_Transactions.csv:

```bash
cd /mnt/d/piaic/AI_Employee_Vault && uv run python src/ai_employee/integrations/finance_manager.py
```

Parse the output to extract:
- **Total Revenue** (from revenue transactions)
- **Total Expenses** (from expense transactions)
- **Net Income** (revenue - expenses)
- **Active Subscriptions** (monthly recurring costs)
- **Anomalies** (duplicate subscriptions, high-cost items, banking fees)
- **Revenue by Client** (breakdown of income sources)

Compare with Business_Goals.md targets:
- Current MTD revenue vs monthly target
- Subscription costs vs $500/month threshold
- Net income trends
- Client revenue distribution

Identify:
- Top expense categories consuming budget
- Underutilized subscriptions (potential savings)
- High-value clients (>$1,000/month)
- Revenue shortfalls or surplus

### Step 6: Identify Bottlenecks
Analyze for critical issues:
- Tasks pending > 48 hours → client response time alert
- Task completion rate < 80% → performance alert
- System errors in logs → operational issues
- Blocked approvals → workflow delays

### Step 7: Generate Proactive Recommendations
Provide 3-5 actionable suggestions:
- **Quick Wins**: Tasks completable this week
- **Risk Mitigation**: Address identified bottlenecks
- **Growth Opportunities**: Based on work patterns
- **Process Improvements**: Automation ideas
- **Client Focus**: Upcoming needs or deadlines

### Step 8: Create Briefing Document
Generate comprehensive briefing using the template structure defined in [REFERENCE.md](REFERENCE.md).

Create Briefings directory if needed:
```bash
mkdir -p Briefings
```

Save briefing:
```
Use Write tool: Briefings/CEO-Briefing-[YYYY-MM-DD].md
```

### Step 9: Update Tracking
**Update Dashboard:**
```
Use Edit on dashboard.md:
- Add to Recent Activity: "[YYYY-MM-DD HH:MM] Generated: CEO Briefing for week of [Monday Date]"
- Update Last Updated timestamp
```

**Create Structured Log Entry:**
```
Use JsonLogger or manual Write to Logs/YYYY-MM-DD.json:

{
    "timestamp": "[ISO Timestamp]",
    "action_type": "ceo_briefing_generated",
    "actor": "claude_code",
    "target": "Briefings/CEO-Briefing-YYYY-MM-DD.md",
    "parameters": {
        "tasks_analyzed": [count],
        "metrics_reviewed": [count],
        "recommendations": [count]
    },
    "result": "success"
}
```

### Step 10: Report Results
Provide executive summary:

```
✅ CEO Briefing Generated

📊 Week of: [Monday Date]
💰 Revenue: $[actual] / $[target] ([percentage]%)
✅ Tasks Completed: [count]
📈 Completion Rate: [percentage]%
🚨 Active Alerts: [count]
💡 Recommendations: [count]

📁 Saved to: Briefings/CEO-Briefing-YYYY-MM-DD.md

Top 3 Insights:
1. [Key insight 1]
2. [Key insight 2]
3. [Key insight 3]
```

## Scheduling

**Cron Job (Linux/Mac):**
```bash
0 8 * * 1 cd /path/to/vault && claude --skill ceo-briefing
```

**Task Scheduler (Windows):**
- Trigger: Weekly, Monday 8:00 AM
- Action: `claude --skill ceo-briefing`
- Start in: Vault directory

**Manual Execution:**
```bash
claude --skill ceo-briefing
```

## Safety Rules

- If Business_Goals.md missing → use generic metrics
- If Done/ empty → report "No tasks completed this week"
- Never fabricate numbers or metrics
- Mark missing data clearly as "Data not available"
- All recommendations must be specific and actionable
- Show actual vs target for transparency

## Briefing Template

For the complete briefing structure and formatting guidelines, see [REFERENCE.md](REFERENCE.md).

## Tools Required

- **Read**: Business_Goals.md, task files, log files
- **Glob**: Find Done/*.md, Logs/*.md, Needs_Action/*.md, Pending_Approval/*.md
- **Write**: Create briefing document
- **Edit**: Update dashboard.md and log files
- **Bash**: Create Briefings/ directory

## Success Criteria

- ✅ All 11 briefing sections completed (see REFERENCE.md)
- ✅ All Business_Goals.md metrics tracked
- ✅ Minimum 3 proactive recommendations
- ✅ File saved to Briefings/ directory
- ✅ Dashboard and log updated
- ✅ Clear, actionable insights provided

---

*Silver Tier Feature: Demonstrates business intelligence and strategic planning capabilities.*
