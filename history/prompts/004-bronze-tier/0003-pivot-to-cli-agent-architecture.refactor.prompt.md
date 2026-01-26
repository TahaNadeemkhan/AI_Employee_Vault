---
id: 0003
title: Pivot to CLI-Agent Architecture
stage: refactor
date: 2026-01-18
surface: agent
model: gemini-2.0-flash-exp
feature: 004-bronze-tier
branch: 004-bronze-tier
user: taha
command: /sp.refactor
labels: [refactor, cli-agent, docker, simplification]
links:
  spec: specs/004-bronze-tier/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/004-bronze-tier/spec.md
 - specs/004-bronze-tier/plan.md
 - specs/004-bronze-tier/tasks.md
tests:
 - none
---

## Prompt

"Refactor the specs, plan, and tasks to reflect the CLI-Agent Architecture. Remove the Microservices/API approach. Focus on the Ralph Loop wrapping `claude`/`gemini` CLIs."

## Response snapshot

Completely overwrote the Bronze Tier documentation.
- **Spec**: Updated to focus on "Containerized Agent Runtime" and "CLI Brain".
- **Plan**: Defined the single-container architecture (Node+Python) and Ralph Loop logic.
- **Tasks**: Reset the task list to build the Dockerfile, Ralph Loop script, and refactor Watchers.

## Outcome

- ✅ Impact: Aligned documentation with the user's correct vision of an "Agentic" system.
- 🧪 Tests: N/A
- 📁 Files: Updated spec.md, plan.md, tasks.md.
- 🔁 Next prompts: Execute Cleanup (Delete old services) and Start Phase 1 (Docker).
- 🧠 Reflection: This architecture is significantly simpler and more powerful for a Hackathon than building a custom API.

## Evaluation notes (flywheel)

- Failure modes observed: None.
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Deleting the `services/api-gateway` folder.