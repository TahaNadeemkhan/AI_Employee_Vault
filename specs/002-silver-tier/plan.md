# Implementation Plan: Silver Tier Refinement

**Branch**: `002-silver-tier-refinement` | **Date**: 2026-01-15 | **Spec**: [specs/002-silver-tier-refinement/spec.md]

## Summary
Implement the Silver Tier perception and action layers: Gmail Watcher, WhatsApp Watcher, and LinkedIn Integration. The system will act as a functional assistant, polling external communications and drafting social media content with Human-in-the-Loop (HITL) approval.

## Technical Context
- **Language/Version**: Python 3.13
- **Perception (Senses)**: 
    - Gmail Watcher (Python/API - Detection only)
    - WhatsApp Watcher (Python/Playwright)
- **Action (Hands)**: 
    - **Google Workspace MCP Server** (Email/Calendar)
    - LinkedIn Poster Skill
- **Brain**: Claude Code with **Ralph Wiggum Stop Hook**.
- **Governance**: `Business_Goals.md` and `Company_Handbook.md`.

## Constitution Check
- **SDD**: Spec updated for proactive Silver requirements. ✅
- **TDD**: Skills will be tested against mock vault data. ✅
- **Iterative**: Moving from Bronze foundation to proactive assistant. ✅
- **Enterprise**: Using MCP for actions and PM2 for process management. ✅

## Project Structure

### Documentation (this feature)
```text
specs/002-silver-tier-refinement/
├── plan.md              # This file
├── research.md          # WhatsApp session persistence & Gmail OAuth logic
├── data-model.md        # Communication schema (Email/Message)
└── tasks.md             # Generated tasks
```

### Source Code Refinement
```text
src/ai_employee/
├── watchers/
│   ├── gmail_watcher.py    # Refine: OAuth2 & Urgency Filtering
│   └── whatsapp_watcher.py # Refine: Playwright Persistent Context
├── integrations/
│   └── linkedin/
│       └── poster.py       # NEW: LinkedIn Action Handler
└── core/
    └── orchestrator.py     # Refine: Trigger processing for new sources
```

## Phase 0: Research (Watchers & Persistence)
1.  **WhatsApp Persistence**: Utilize `storage_state` in Playwright to maintain session.
2.  **MCP Setup**: Configure `google-workspace` MCP server for Claude.
3.  **Ralph Wiggum Loop**: Implement the shell wrapper logic for task persistence.

## Phase 1: Design

### 1. Watchers (Perception)
- **Gmail**: Detects unread/urgent emails -> Creates `.md` in `Needs_Action`.
- **WhatsApp**: Persistent Playwright session -> Monitors unread chats -> Creates `.md` in `Needs_Action`.

### 2. Reasoning (Brain)
- **Ralph Wiggum Loop**: Orchestrator triggers `claude` with a prompt. If task not in `/Done`, re-injects.
- **Plan.md**: Claude MUST create a plan file for any multi-step task.

### 3. Proactive Partnership (Business Handover)
- **CEO Briefing**: Skill that reads `Bank_Transactions.csv` and `Business_Goals.md` to generate a report.
- **LinkedIn Sales**: Skill that drafts posts aligned with revenue targets in `Business_Goals.md`.

## Phase 2: Tasks
- [ ] Install and configure Google Workspace MCP.
- [ ] Refine Gmail/WhatsApp Python watchers for perception.
- [ ] Implement Ralph Wiggum shell hook.
- [ ] Create `ceo-briefing` and `linkedin-sales` agent skills.
- [ ] Configure `cron` for Sunday night audits.

## Complexity Tracking
| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Playwright for WhatsApp | No official API available for personal accounts. | Unofficial APIs are prone to bans/instability. |