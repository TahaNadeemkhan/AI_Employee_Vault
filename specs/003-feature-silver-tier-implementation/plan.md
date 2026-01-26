# Implementation Plan: Silver Tier (Skill-First Architecture)

**Branch**: `003-feature-silver-tier-implementation` | **Date**: 2026-01-16 | **Spec**: `specs/003-feature-silver-tier-implementation/spec.md`

## Summary
Migrate all AI functionality to **Agent Skills**. The system will operate as a "Skill-Based Agent" where Python scripts act as sensors (Watchers) and Claude Skills act as the brain.

## Technical Context
- **Skills Location**: `.claude/skills/`
- **Skill Format**: `SKILL.md` (Instructions) + `scripts/` (Heavy Logic)
- **Orchestrator**: Simplified to a dispatcher that triggers skills based on file events.

## Constitution Check
- **Skill-First**: Principles VII enforced. ✅
- **SDD**: Spec updated. ✅
- **TDD**: Skills will be verified by discovery. ✅

## Project Structure

### Agent Skills Inventory (`.claude/skills/`)

1.  **`email-triage/`**:
    *   `SKILL.md`: Rules for analyzing emails.
    *   `REFERENCE.md`: Urgency matrix.
    *   `scripts/gmail_watcher.py`: Sensor logic.
2.  **`whatsapp-handler/`**:
    *   `SKILL.md`: Rules for chat responses.
    *   `scripts/whatsapp_watcher.py`: Playwright sensor.
3.  **`process-tasks/`**:
    *   `SKILL.md`: Logic for creating `Plan.md` and iterating.
4.  **`linkedin-poster/`**:
    *   `SKILL.md`: Drafting sales posts from `Business_Goals.md`.
5.  **`ceo-briefing/`**:
    *   `SKILL.md`: Weekly audit logic.
    *   `scripts/audit_csv.py`: Token-efficient CSV parsing.
6.  **`dashboard-updater/`**:
    *   `SKILL.md`: Updates `Dashboard.md`.
7.  **`file-processor/`**:
    *   `SKILL.md`: Moves files (Inbox -> Done).
8.  **`watcher-coordinator/`**:
    *   `SKILL.md`: Manages PM2/Watcher health.
9.  **`approval-handler/`**:
    *   `SKILL.md`: Manages HITL flow.

## Phase 1: Infrastructure
- Setup `.mcp.json` and `.env`.
- Create `scripts/ralph-loop.sh`.

## Phase 2: Skill Implementation
- Create directory structures for all 9 skills.
- Migrate existing logic (Gmail/WhatsApp) into `scripts/` subfolders of their respective skills.
- Write `SKILL.md` for each.

## Phase 3: Verification
- Verify `claude --list-skills` shows all 9 skills.
- Verify end-to-end flow: Email -> Triage Skill -> Plan Skill -> Reply.
