# Data Model: Bronze Tier - Cloud-Native Foundation

**Created**: 2026-01-18
**Phase**: 1 (Design & Contracts)
**Status**: Complete

## Overview

Data model for Bronze Tier AI Employee system. Models are implemented as Pydantic classes for type safety and automatic validation. SQLite stores metadata, filesystem stores markdown content.

---

## Entities

### 1. Task

**Description**: Represents actionable item from email or manual user input

**Attributes**:

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `id` | UUID | Yes | Unique task identifier | UUID4 format |
| `title` | str | Yes | Task title/subject | 1-200 chars |
| `content` | str | Yes | Full task description (markdown) | Non-empty |
| `source` | Enum[email, manual] | Yes | How task was created | email or manual |
| `priority` | Enum[high, medium, low] | Yes | Task urgency | Default: medium |
| `folder` | str | Yes | Current vault folder | One of: Inbox, Needs_Action, Plans, Pending_Approval, Done, Errors |
| `status` | Enum[pending, in_progress, done, error] | Yes | Processing status | Default: pending |
| `created_at` | datetime | Yes | Creation timestamp | ISO 8601 format |
| `updated_at` | datetime | Yes | Last modification timestamp | Auto-updated on change |
| `metadata` | dict | No | Additional data (email ID, sender, etc.) | JSON serializable |

**Lifecycle**:
```
Inbox → Needs_Action → [Plans created] → [Pending_Approval if risky] → Done
                                      ↓
                                   Errors (if processing fails)
```

**Pydantic Model**:
```python
from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID, uuid4
from enum import Enum

class TaskSource(str, Enum):
    EMAIL = "email"
    MANUAL = "manual"

class TaskPriority(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    ERROR = "error"

class Task(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)
    source: TaskSource
    priority: TaskPriority = TaskPriority.MEDIUM
    folder: str = Field(pattern="^(Inbox|Needs_Action|Plans|Pending_Approval|Done|Errors)$")
    status: TaskStatus = TaskStatus.PENDING
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: dict = Field(default_factory=dict)

    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "title": "Respond to client inquiry about pricing",
                "content": "Client asked about enterprise pricing. Need to send quote.",
                "source": "email",
                "priority": "high",
                "folder": "Needs_Action",
                "status": "pending",
                "metadata": {"email_id": "18d1a2b3c4d5e6f7", "sender": "client@example.com"}
            }
        }
```

**Storage**:
- **Metadata**: SQLite table `tasks` (see research.md for schema)
- **Content**: Markdown file at `vault/{folder}/{id}.md` with YAML frontmatter

**File Format**:
```markdown
---
id: 550e8400-e29b-41d4-a716-446655440000
title: Respond to client inquiry about pricing
source: email
priority: high
status: pending
created_at: 2026-01-18T10:30:00Z
metadata:
  email_id: 18d1a2b3c4d5e6f7
  sender: client@example.com
---

# Respond to client inquiry about pricing

Client asked about enterprise pricing. Need to send quote with:
- Pricing tiers
- Volume discounts
- Implementation timeline
```

---

### 2. Action Plan

**Description**: Claude-generated steps to complete a task

**Attributes**:

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `id` | UUID | Yes | Unique plan identifier | UUID4 format |
| `task_id` | UUID | Yes | Associated task ID | References Task.id |
| `steps` | List[str] | Yes | Ordered action steps | 1-20 steps, each 1-500 chars |
| `approval_required` | bool | Yes | Requires human approval? | Default: False |
| `risk_level` | Enum[low, medium, high] | Yes | Risk assessment | Based on $$ or reputation |
| `estimated_cost` | float | No | Estimated financial cost (USD) | ≥ 0 |
| `created_at` | datetime | Yes | Generation timestamp | ISO 8601 format |
| `created_by` | str | Yes | LLM provider used | e.g., "claude-sonnet-4-5" |

**Pydantic Model**:
```python
class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class ActionPlan(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    task_id: UUID
    steps: list[str] = Field(min_length=1, max_length=20)
    approval_required: bool = False
    risk_level: RiskLevel = RiskLevel.LOW
    estimated_cost: float | None = Field(default=None, ge=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: str  # LLM provider + model

    class Config:
        json_schema_extra = {
            "example": {
                "id": "660e8400-e29b-41d4-a716-446655440001",
                "task_id": "550e8400-e29b-41d4-a716-446655440000",
                "steps": [
                    "Review current enterprise pricing structure",
                    "Calculate volume discount for 100+ users",
                    "Draft email with pricing breakdown",
                    "Send email to client"
                ],
                "approval_required": False,
                "risk_level": "low",
                "created_by": "claude-sonnet-4-5"
            }
        }
```

**Storage**:
- **File**: `vault/Plans/{task_id}-plan.md`

**File Format**:
```markdown
---
id: 660e8400-e29b-41d4-a716-446655440001
task_id: 550e8400-e29b-41d4-a716-446655440000
approval_required: false
risk_level: low
created_by: claude-sonnet-4-5
created_at: 2026-01-18T10:35:00Z
---

# Action Plan: Respond to client inquiry about pricing

## Steps

- [ ] Review current enterprise pricing structure
- [ ] Calculate volume discount for 100+ users
- [ ] Draft email with pricing breakdown
- [ ] Send email to client

## Risk Assessment

**Risk Level**: Low
**Approval Required**: No
**Estimated Cost**: $0
```

---

### 3. Approval Request

**Description**: Human review required before executing risky action

**Attributes**:

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `id` | UUID | Yes | Unique approval ID | UUID4 format |
| `plan_id` | UUID | Yes | Associated plan ID | References ActionPlan.id |
| `action_type` | str | Yes | Type of action requiring approval | e.g., "payment", "email_send", "post" |
| `risk_reason` | str | Yes | Why approval needed | Non-empty explanation |
| `estimated_cost` | float | No | Financial impact (USD) | ≥ 0 |
| `status` | Enum[pending, approved, rejected, expired] | Yes | Approval status | Default: pending |
| `created_at` | datetime | Yes | Request timestamp | ISO 8601 format |
| `expires_at` | datetime | Yes | Expiration (24h from creation) | created_at + 24h |
| `reviewed_at` | datetime | No | Review timestamp | Set on approval/rejection |
| `reviewed_by` | str | No | Who reviewed (user email) | Set on approval/rejection |
| `review_comment` | str | No | Reviewer notes | Optional |

**Pydantic Model**:
```python
class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"

class ApprovalRequest(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    plan_id: UUID
    action_type: str
    risk_reason: str = Field(min_length=1)
    estimated_cost: float | None = Field(default=None, ge=0)
    status: ApprovalStatus = ApprovalStatus.PENDING
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime  # Set to created_at + 24h
    reviewed_at: datetime | None = None
    reviewed_by: str | None = None
    review_comment: str | None = None

    @property
    def is_expired(self) -> bool:
        return datetime.utcnow() > self.expires_at and self.status == ApprovalStatus.PENDING

    class Config:
        json_schema_extra = {
            "example": {
                "id": "770e8400-e29b-41d4-a716-446655440002",
                "plan_id": "660e8400-e29b-41d4-a716-446655440001",
                "action_type": "payment",
                "risk_reason": "Payment of $150 for domain renewal",
                "estimated_cost": 150.0,
                "status": "pending",
                "expires_at": "2026-01-19T10:30:00Z"
            }
        }
```

**Storage**:
- **File**: `vault/Pending_Approval/{id}.md`

**File Format**:
```markdown
---
id: 770e8400-e29b-41d4-a716-446655440002
plan_id: 660e8400-e29b-41d4-a716-446655440001
action_type: payment
status: pending
created_at: 2026-01-18T10:30:00Z
expires_at: 2026-01-19T10:30:00Z
---

# Approval Required: Payment

**Action**: Payment of $150 for domain renewal

**Risk Reason**: Payment exceeds $50 threshold

**Estimated Cost**: $150.00

**Status**: ⏳ Pending Approval

**Expires**: 2026-01-19 10:30 UTC (24 hours)

---

## How to Approve

1. Review the action details above
2. If approved, move this file to `vault/Approved/`
3. If rejected, move this file to `vault/Done/` with "REJECTED:" prefix
```

---

### 4. Provider Health

**Description**: Real-time status of LLM provider

**Attributes**:

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `provider` | str | Yes | Provider name | e.g., "claude", "gemini" |
| `status` | Enum[up, down, degraded] | Yes | Current status | Default: up |
| `last_check` | datetime | Yes | Last health check time | ISO 8601 format |
| `error_message` | str | No | Error details if down | None when status=up |
| `latency_ms` | float | No | Last request latency (ms) | ≥ 0 |

**Pydantic Model**:
```python
class ProviderStatus(str, Enum):
    UP = "up"
    DOWN = "down"
    DEGRADED = "degraded"

class ProviderHealth(BaseModel):
    provider: str
    status: ProviderStatus = ProviderStatus.UP
    last_check: datetime = Field(default_factory=datetime.utcnow)
    error_message: str | None = None
    latency_ms: float | None = Field(default=None, ge=0)

    class Config:
        json_schema_extra = {
            "example": {
                "provider": "claude",
                "status": "up",
                "last_check": "2026-01-18T10:30:00Z",
                "latency_ms": 850.5
            }
        }
```

**Storage**:
- **In-memory only** (exposed via `/health` endpoint, recorded in Prometheus)

---

## Relationships

```
Task (1) ──→ (0..n) ActionPlan
ActionPlan (1) ──→ (0..1) ApprovalRequest
```

**Constraints**:
- A Task can have multiple Plans (e.g., Claude generates new plan after feedback)
- A Plan can have at most 1 ApprovalRequest (risky actions need approval once)
- Deleting a Task cascades to Plans and ApprovalRequests (not implemented in Bronze - manual cleanup)

---

## Database Schema (SQLite)

```sql
-- Tasks table
CREATE TABLE tasks (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    source TEXT NOT NULL CHECK(source IN ('email', 'manual')),
    priority TEXT NOT NULL CHECK(priority IN ('high', 'medium', 'low')),
    folder TEXT NOT NULL CHECK(folder IN ('Inbox', 'Needs_Action', 'Plans', 'Pending_Approval', 'Done', 'Errors')),
    status TEXT NOT NULL CHECK(status IN ('pending', 'in_progress', 'done', 'error')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata TEXT  -- JSON string
);

CREATE INDEX idx_tasks_folder ON tasks(folder);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_created_at ON tasks(created_at DESC);

-- Trigger for updated_at
CREATE TRIGGER update_tasks_timestamp
AFTER UPDATE ON tasks
FOR EACH ROW
BEGIN
    UPDATE tasks SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

-- Action Plans table
CREATE TABLE action_plans (
    id TEXT PRIMARY KEY,
    task_id TEXT NOT NULL REFERENCES tasks(id),
    approval_required INTEGER NOT NULL DEFAULT 0,  -- Boolean: 0=false, 1=true
    risk_level TEXT NOT NULL CHECK(risk_level IN ('low', 'medium', 'high')),
    estimated_cost REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by TEXT NOT NULL
);

CREATE INDEX idx_plans_task_id ON action_plans(task_id);

-- Approval Requests table
CREATE TABLE approval_requests (
    id TEXT PRIMARY KEY,
    plan_id TEXT NOT NULL REFERENCES action_plans(id),
    action_type TEXT NOT NULL,
    risk_reason TEXT NOT NULL,
    estimated_cost REAL,
    status TEXT NOT NULL CHECK(status IN ('pending', 'approved', 'rejected', 'expired')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL,
    reviewed_at TIMESTAMP,
    reviewed_by TEXT,
    review_comment TEXT
);

CREATE INDEX idx_approvals_status ON approval_requests(status);
CREATE INDEX idx_approvals_expires_at ON approval_requests(expires_at);
```

---

## Validation Rules

### Task Validation
1. Title must be 1-200 characters (prevent empty or excessive titles)
2. Folder must match vault structure (Inbox, Needs_Action, etc.)
3. Status transitions must be valid: pending → in_progress → done (no backward movement)

### Action Plan Validation
1. Must have 1-20 steps (prevent empty plans or excessive complexity)
2. If `estimated_cost` > $50, `approval_required` MUST be True
3. If `risk_level` is "high", `approval_required` MUST be True

### Approval Request Validation
1. `expires_at` MUST be `created_at` + 24 hours (enforced at creation)
2. Cannot approve/reject after expiration (status → expired automatically)
3. `reviewed_by` MUST be set when status changes to approved/rejected

---

## Data Migration (Bronze → Silver)

When migrating to Silver tier (PostgreSQL + S3):

1. **SQLite → PostgreSQL**:
   - Export schema (same tables, but use proper UUID type)
   - Use pgloader or custom script
   - Add foreign key constraints (not enforced in SQLite)

2. **Local FS → S3**:
   - Upload markdown files to S3 bucket
   - Update `file_path` in metadata to S3 URLs
   - Keep local cache for offline access

3. **Schema Changes**:
   - Add `user_id` column (multi-user support)
   - Add `provider_id` to action_plans (multi-provider tracking)

---

## Status

✅ **Data model complete** - Ready for API contract generation (Phase 1)
