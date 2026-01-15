<!--
Sync Impact Report:
- Version change: Initial Template -> 1.0.0
- Principles Established:
  - I. Spec-Driven Development (SDD)
  - II. Test-Driven Development (TDD)
  - III. Iterative Tiered Delivery
  - IV. Enterprise Architecture
  - V. Security & Privacy (Local-First)
  - VI. Human-in-the-Loop (HITL)
- Added Sections: Governance, Sync Impact Report
- Templates Verified: plan-template.md (has Constitution Check), tasks-template.md (has Tests section)
- Follow-up TODOs: Implement initial test harness to support Principle II immediately.
-->

# AI Employee Vault Constitution

## Core Principles

### I. Spec-Driven Development (SDD)
**No Code Without a Spec.**
Every feature or significant change must start with a specification in `specs/`. We do not write code based on vague ideas. The flow is strictly: `Spec` -> `Plan` -> `Tasks` -> `Code`. This prevents "scope creep" and ensures we are building the right thing.

### II. Test-Driven Development (TDD)
**Red-Green-Refactor is Non-Negotiable.**
Tests must be written *before* or *in parallel* with implementation. A feature is not "Done" until:
1.  Tests exist (Unit/Integration).
2.  Tests pass (Green).
3.  Code is refactored for clarity.
**Violations:** Committing code without tests is a breach of this constitution.

### III. Iterative Tiered Delivery
**Complete & Verify Before Advancing.**
We adhere to the Hackathon Tiers: Bronze -> Silver -> Gold. We do not jump to "Silver" features (e.g., WhatsApp) if "Bronze" features (e.g., Vault Basic Watcher) are buggy. Each tier must be fully functional and tested before moving to the next.

### IV. Enterprise Architecture
**Quality Over Speed.**
This is not a hacky script collection. It is an enterprise application.
1.  **Structure:** All core logic resides in `src/ai_employee/` (package structure). Root scripts are thin wrappers only.
2.  **Typing:** Python type hints (`typing`) are mandatory for all function signatures.
3.  **Logging:** No `print()` statements. Use structured `logging`.
4.  **Error Handling:** rigorous try/except blocks with specific exceptions.

### V. Security & Privacy (Local-First)
**Zero Trust for Secrets.**
1.  **Secrets:** API Keys, Tokens, and Passwords live in `.env` ONLY. They are *never* committed.
2.  **Local-First:** User data lives in the local Obsidian Vault. It is not sent to the cloud unless explicitly required for an action (and approved).
3.  **Blind Agents:** Cloud components (Platinum Tier) must never have access to local secrets.

### VI. Human-in-the-Loop (HITL)
**Explicit Approval for Actions.**
Any action with financial impact (>$50) or reputation risk (Public Posting) requires a human approval step. The system *waits* for a file move (e.g., `Pending_Approval` -> `Approved`). We do not automate risky actions blindly.

## Governance

This Constitution is the supreme law of the codebase. It supersedes any "quick hacks" or "temporary fixes".

**Amendment Procedure:**
Changes to this Constitution require a documented reason (e.g., "New Hackathon Tier added"). Version must be bumped.

**Compliance:**
All Pull Requests and Plans must be checked against these 6 Principles. If a Plan violates TDD or SDD, it must be rejected.

**Version**: 1.0.0 | **Ratified**: 2026-01-15 | **Last Amended**: 2026-01-15