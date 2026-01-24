---
name: linkedin-poster
description: Draft engaging LinkedIn posts about business accomplishments aligned with revenue targets and strategic objectives from Business_Goals.md. Creates HITL approval requests with multiple post variations scored for goal alignment (40 pts revenue mention + 30 pts objectives + 30 pts strategic focus = 100 max).
---

# LinkedIn Poster

Generate professional LinkedIn content aligned with business goals to showcase accomplishments, build brand presence, and generate sales leads through strategic social media engagement.

## Overview

This skill creates LinkedIn posts that:
- Analyze recent accomplishments from `/Done` folder (past 7 days)
- Parse `Business_Goals.md` to extract revenue targets and strategic objectives
- Generate 3 post variations (Professional, Casual, Technical)
- Calculate alignment scores (0-100) based on goal mentions
- Create HITL approval requests in `/Pending_Approval`

**When to use:** When ready to share business accomplishments on LinkedIn with goal-aligned messaging.

## Workflow

### Step 1: Parse Business Goals

Before selecting accomplishments, load current business targets:

```python
from ai_employee.utils.business_goals import BusinessGoalsParser

parser = BusinessGoalsParser(vault_path=".")
goals = parser.parse()

# Available data:
# - goals.revenue_target (int) - Q1 target in dollars (e.g., 10000)
# - goals.current_mtd (int) - Month-to-date revenue (e.g., 4500)
# - goals.remaining (int) - Remaining to target (e.g., 5500)
# - goals.progress_percentage() (float) - Progress % (e.g., 45.0)
# - goals.objectives (List[str]) - Strategic objectives
```

**Example Business_Goals.md format:**
```markdown
## Revenue Targets
- **Q1 Target**: $10,000
- **Current MTD**: $4,500

## Strategic Objectives
- Launch AI automation service
- Acquire 5 enterprise clients
- Build LinkedIn presence
```

If `Business_Goals.md` doesn't exist, defaults to zeros and empty list (graceful handling).

### Step 2: Analyze Recent Accomplishments

Find completed tasks from past 7 days:

```bash
# Use Glob tool
Glob: "Done/*.md"
```

For each file, read and identify:
- **Client Wins**: Successful projects, satisfied clients, measurable results
- **Automation Achievements**: Time saved, efficiency gains, innovative solutions
- **Revenue Milestones**: Deals closed, contracts signed, income generated
- **Technical Innovations**: New tools implemented, problems solved
- **Strategic Progress**: Objectives achieved from Business_Goals.md

Filter for share-worthy accomplishments:
- Has clear business value or quantifiable impact
- Demonstrates expertise relevant to target audience
- Provides educational value or insights
- Aligns with personal/business brand
- NOT confidential or client-sensitive

### Step 3: Select Top Accomplishment

Prioritize accomplishments by alignment score potential:

**High alignment (score ≥60):**
1. Revenue-generating wins with $ amounts (gets +40 pts)
2. Accomplishments advancing strategic objectives (gets +30 pts)
3. Technical solutions using AI/automation keywords (gets +30 pts)

**Medium alignment (score 30-59):**
4. Client wins without revenue mention
5. General automation achievements
6. Technical innovations

**Low alignment (score <30):**
7. Personal learnings (use sparingly)
8. Community engagement posts

### Step 4: Draft Post Variations

Create 3 LinkedIn post variations. Each must include:

**Structure:**
- **Hook** (1-2 lines): Capture attention, spark curiosity
- **Body** (3-5 short paragraphs): Tell story, provide value
- **Call-to-Action**: Encourage engagement

**Variation 1: Professional**
- Formal tone, industry terminology
- Focus on business value and ROI
- **Include revenue progress** if possible (e.g., "We've hit $4,500 toward our $10,000 Q1 goal")
- Target: Executives, decision-makers, enterprise clients

**Variation 2: Casual/Storytelling**
- Conversational tone, personal narrative
- Focus on journey, challenges, lessons learned
- **Mention strategic objectives** naturally (e.g., "Part of our mission to automate repetitive tasks")
- Target: Peers, fellow entrepreneurs, community builders

**Variation 3: Technical/Educational**
- Technical depth, implementation details
- Focus on methodology, tools, problem-solving
- **Use strategic keywords** (AI, automation, efficiency, scale, optimize)
- Target: Developers, technical professionals, learners

**LinkedIn best practices for all variations:**
- Length: 1,300-2,000 characters (ideal engagement range)
- Formatting: Line breaks every 2-3 lines for readability
- Hashtags: 3-5 relevant at the end
- Emojis: 2-3 tasteful (optional)
- Question: End with engagement prompt

### Step 5: Calculate Alignment Scores

For each variation, calculate alignment with business goals:

```python
from ai_employee.utils.business_goals import calculate_alignment_score

score = calculate_alignment_score(post_text, goals)
# Returns: 0-100 integer

# Scoring breakdown:
# +40 pts: Mentions revenue/money/financial progress/$
# +30 pts: References strategic objectives from goals
# +30 pts: Uses strategic keywords (AI, automation, efficiency, growth, etc.)
```

**Scoring examples:**
- "We hit $4,500 toward $10K Q1! AI automation saves clients 20h/week" → 100 pts
- "Launched our AI automation service for enterprise clients" → 60 pts
- "Sharing thoughts on business growth" → 30 pts
- "Random tech observation" → 0 pts

**Target:** Aim for ≥60 score (goal-aligned posts perform better).

### Step 6: Create Approval Request

Generate HITL approval document with all three variations and scores:

```bash
# Create directory if needed
mkdir -p Pending_Approval
```

Use Write tool to create:

**File:** `Pending_Approval/LINKEDIN-Post-[YYYY-MM-DD-HHMM].md`

**Format:**
```markdown
---
type: linkedin_approval
accomplishment: [Task from Done/]
generated: [ISO timestamp]
alignment_scores:
  variation_1: [score]
  variation_2: [score]
  variation_3: [score]
status: pending
---

# LinkedIn Post Approval Request

**Accomplishment:** [Task name from Done/]
**Impact:** [Quantified result - e.g., "Generated $2,500 revenue" or "Saved 10 hours/week"]
**Generated:** [Timestamp]

**Business Goals Context:**
- Revenue Progress: $[current_mtd] / $[revenue_target] ([progress]%)
- Strategic Focus: [objectives list]

---

## Variation 1: Professional (Score: [X]/100)

[Post text here]

**Why this score:**
- Revenue mention: [Yes/No] (+40 pts)
- Objectives mention: [Yes/No] (+30 pts)
- Strategic keywords: [Yes/No] (+30 pts)

---

## Variation 2: Casual (Score: [X]/100)

[Post text here]

**Why this score:**
- Revenue mention: [Yes/No] (+40 pts)
- Objectives mention: [Yes/No] (+30 pts)
- Strategic keywords: [Yes/No] (+30 pts)

---

## Variation 3: Technical (Score: [X]/100)

[Post text here]

**Why this score:**
- Revenue mention: [Yes/No] (+40 pts)
- Objectives mention: [Yes/No] (+30 pts)
- Strategic keywords: [Yes/No] (+30 pts)

---

## Approval Instructions

**To approve:**
1. Select your preferred variation (1, 2, or 3)
2. Edit if needed
3. Move this file to `/Approved` folder
4. AI Employee will handle posting (if LinkedIn integration enabled)

**To reject:** Delete this file or move to `/Rejected`

**Recommended:** Choose the variation with highest alignment score for better engagement.
```

### Step 7: Notify User

After creating approval request:

```
✅ LinkedIn post approval request created
📄 File: Pending_Approval/LINKEDIN-Post-[timestamp].md
🎯 Alignment Scores: Var1=[score], Var2=[score], Var3=[score]
💡 Recommendation: [Variation X has highest score ([Y]/100)]

Next steps:
1. Review variations in Pending_Approval/
2. Select preferred version
3. Move to /Approved to publish
```

## Resources

### Python Module: business_goals.py

Location: `src/ai_employee/utils/business_goals.py`

**Key classes and functions:**

```python
class BusinessGoals(BaseModel):
    revenue_target: int = 0
    current_mtd: int = 0
    remaining: int = 0
    objectives: List[str] = []

    def progress_percentage() -> float
    def update_remaining()

class BusinessGoalsParser:
    def __init__(vault_path: Path)
    def parse() -> BusinessGoals

def calculate_alignment_score(post_text: str, goals: BusinessGoals) -> int
```

**Usage:** Import and call as shown in Step 1 and Step 5.

### Example Post Templates

See `references/post_templates.md` for:
- Revenue milestone post examples
- Client win announcement templates
- Technical achievement posts
- Objective-aligned messaging patterns

## Tips for High Alignment Scores

**To maximize alignment (target ≥60):**

1. **Revenue mentions (+40 pts):**
   - "We've reached $X toward our $Y Q1 target"
   - "Closed a $Z deal this month"
   - "Revenue up X% from last quarter"
   - "Hit our sales goal 2 weeks early"

2. **Objectives mentions (+30 pts):**
   - Directly reference objectives from Business_Goals.md
   - "Part of our mission to [objective]"
   - "Advancing our goal of [objective]"
   - Use keywords from objective text

3. **Strategic keywords (+30 pts):**
   - AI, automation, efficiency, growth, client
   - Innovation, scale, optimize, strategy, vision
   - Natural integration (not keyword stuffing)

**Example high-scoring post:**
```
Excited to share we've hit $4,500 this month toward our $10,000 Q1 goal! 🎯

Our new AI automation service is helping enterprise clients save 20+ hours/week on repetitive tasks.

This aligns perfectly with our mission to scale efficiency through innovative solutions.

What repetitive tasks are slowing your team down? Drop a comment - happy to share insights! 💡

#AI #Automation #BusinessGrowth
```
**Score: 100/100** (revenue ✓, objectives ✓, strategic keywords ✓)
