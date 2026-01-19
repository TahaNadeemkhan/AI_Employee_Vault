---
name: skill-writer
description: Intelligently creates new Agent Skills with appropriate structure, scripts, and documentation based on the skill's complexity and purpose
---

# Skill Writer - Meta-Skill for Creating Skills

## Purpose
This skill analyzes a user's skill requirements and generates a properly structured Agent Skill with:
- Optimal folder structure (only what's needed)
- Well-written SKILL.md with clear instructions
- Scripts when beneficial (for token optimization)
- Reference docs only when complex domain knowledge is required
- Best practices from Anthropic's guidelines

## When to Use This Skill
- User asks: "Create a skill for [task]"
- User says: "I need to automate [workflow]"
- User wants to package expertise into a reusable skill

## Skill Analysis Framework

Before creating files, analyze the requested skill along these dimensions:

### 1. Complexity Assessment
- **Simple** (Markdown only): Procedural workflows, checklists, guidelines
- **Medium** (Markdown + References): Domain knowledge, multi-step processes
- **Complex** (Markdown + Scripts + References): Data processing, validation, external integrations

### 2. Token Optimization Analysis
Ask: "Would this logic consume 100+ tokens if written as prose?"
- YES → Create a script (0 tokens when executed)
- NO → Keep as Markdown instructions

### 3. Structure Decision Tree

```
Does the skill need...
├─ Complex validation/data processing? → scripts/
├─ API schemas, form mappings, large reference data? → REFERENCE.md or reference/
├─ Multiple distinct workflows? → WORKFLOWS.md
├─ External integration examples? → EXAMPLES.md
└─ None of the above? → Just SKILL.md (keep it simple!)
```

## Creation Process

### Step 1: Gather Requirements
Ask clarifying questions:
1. "What specific task should this skill handle?"
2. "Are there complex rules, validation, or data transformations involved?"
3. "Will this need to integrate with external systems?"
4. "Should this skill work across Claude Code, claude.ai, and API?"

### Step 2: Determine Skill Architecture

Use this decision matrix:

| Skill Type | SKILL.md | scripts/ | REFERENCE.md | Other Files |
|------------|----------|----------|--------------|-------------|
| **Guideline/Checklist** | ✅ Required | ❌ No | ❌ No | ❌ No |
| **Workflow with Rules** | ✅ Required | ⚠️ If >100 token logic | ⚠️ If complex domain | ❌ No |
| **Data Processing** | ✅ Required | ✅ Yes (token optimization) | ⚠️ If needed | ⚠️ Templates |
| **External Integration** | ✅ Required | ✅ Yes (API calls) | ✅ Yes (API docs) | ✅ EXAMPLES.md |

### Step 3: Create Folder Structure

**Base Structure (Always):**
```
{skill-name}/
└── SKILL.md
```

**Add Only If Needed:**
```
{skill-name}/
├── SKILL.md              # Always required
├── REFERENCE.md          # Only if: APIs, schemas, large tables
├── WORKFLOWS.md          # Only if: Multiple distinct procedures
├── EXAMPLES.md           # Only if: Complex integration patterns
└── scripts/              # Only if: Token optimization needed
    ├── validate.py       # Deterministic logic
    ├── process_data.py   # Data transformations
    └── integrate_api.py  # External calls
```

### Step 4: Write SKILL.md Content

Follow this template structure:

```markdown
---
name: {kebab-case-name}
description: {Clear, specific, action-oriented description for Claude's routing}
---

# {Skill Name}: {One-Line Purpose}

## When to Use This Skill
- [Specific trigger: user request pattern]
- [Specific trigger: file type or context]
- [Specific trigger: workflow stage]

## Instructions

### Step 1: {First Action}
- {Specific instruction}
- {Conditional logic if needed}
- {File to read/write}

### Step 2: {Second Action}
- {Continue workflow}
- If {condition}, refer to REFERENCE.md section {X}
- For {complex operation}, run: `python scripts/{script_name}.py {args}`

### Step 3: {Output/Completion}
- Save result to {location}
- Update Dashboard.md with {summary}
- Mark task complete in {tracking file}

## Output Format
{Specify expected output structure}

## Error Handling
- If {error condition}: {recovery action}
- For missing {resource}: {fallback behavior}
```

### Step 5: Create Scripts (Token Optimization)

**When to create a script:**
- Validation logic >50 lines of prose
- Data transformations (CSV, JSON, XML)
- API calls with complex auth/retry logic
- Mathematical calculations
- File format conversions

**Script Template:**
```python
#!/usr/bin/env python3
"""
{Script Purpose}

Usage:
    python {script_name}.py --input {arg} --output {arg}

Returns:
    JSON output with keys: {list expected keys}
"""

import sys
import json
import argparse

def main():
    parser = argparse.ArgumentParser(description="{Description}")
    parser.add_argument('--input', required=True, help='{Input description}')
    parser.add_argument('--output', required=True, help='{Output description}')
    
    args = parser.parse_args()
    
    try:
        # Core logic here
        result = process(args.input)
        
        # Always output JSON for easy parsing
        print(json.dumps({
            "status": "success",
            "data": result,
            "message": "{Success message}"
        }))
        
    except Exception as e:
        print(json.dumps({
            "status": "error",
            "message": str(e)
        }), file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
```

### Step 6: Create REFERENCE.md (Only If Needed)

**Include REFERENCE.md when:**
- API documentation (endpoints, auth, parameters)
- Database schemas with 5+ tables
- Form field mappings (20+ fields)
- Complex business rules that would clutter SKILL.md

**Structure:**
```markdown
# {Skill Name} Reference

## API Documentation
### Endpoint: {name}
- Method: {GET/POST}
- URL: {url}
- Auth: {type}
- Parameters:
  - `{param}`: {description}

## Data Schemas
### {Schema Name}
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| {field} | {type} | {yes/no} | {description} |

## Business Rules
1. {Rule}: {explanation}
2. {Rule}: {explanation}
```

## Best Practices Checklist

Before finalizing the skill, verify:

- [ ] **Name is kebab-case** (e.g., `email-triage`, not `Email_Triage`)
- [ ] **Description is action-oriented** ("Draft professional email replies based on..." not "A skill for emails")
- [ ] **SKILL.md has clear "When to Use" section** (helps Claude's routing)
- [ ] **Instructions are step-by-step** (numbered or bulleted)
- [ ] **Scripts output JSON** (easy for Claude to parse)
- [ ] **No unnecessary files** (only create scripts/references if truly needed)
- [ ] **File references are explicit** ("Read /Clients/known_clients.md" not "check clients")
- [ ] **Error handling is included** (what to do when things fail)
- [ ] **Output format is specified** (Claude knows what to produce)

## Anti-Patterns to Avoid

❌ **Don't:**
- Create scripts for simple logic (<20 lines of prose)
- Include reference docs for information that fits in SKILL.md
- Use vague descriptions like "Handles email stuff"
- Write prose instead of step-by-step instructions
- Nest references too deep (file A → file B → file C)
- Forget frontmatter (---name/description---)

✅ **Do:**
- Keep SKILL.md under 200 lines when possible
- Use scripts for token-heavy operations
- Make descriptions specific for routing
- Include concrete examples in instructions
- Test the skill with a sample workflow

## Example Skill Profiles

### Profile: Simple Checklist Skill
**Use Case:** Code review checklist
**Structure:** SKILL.md only
**Size:** ~100 lines
**Token Cost:** ~50 tokens at startup, ~200 when activated

### Profile: Medium Workflow Skill
**Use Case:** Invoice generation
**Structure:** SKILL.md + REFERENCE.md (tax rates, client data schema)
**Size:** ~200 lines total
**Token Cost:** ~100 tokens at startup, ~500 when activated

### Profile: Complex Processing Skill
**Use Case:** PDF form filling
**Structure:** SKILL.md + scripts/ (validate.py, fill_form.py) + REFERENCE.md
**Size:** ~300 lines markdown, ~200 lines Python
**Token Cost:** ~100 tokens at startup, ~300 during use (scripts execute without context load)

## Output Template

After analysis, create the skill with this structure:

```
Creating skill: {skill-name}

📁 Folder Structure:
{skill-name}/
├── SKILL.md
[├── REFERENCE.md]  # If needed
[├── scripts/]      # If needed
    [├── {script}.py]

📊 Estimated Token Usage:
- At startup: ~{X} tokens (name + description)
- When activated: ~{Y} tokens (instructions + selective file reads)
- Script execution: ~{Z} tokens (output only)

💾 Files created:
1. {skill-name}/SKILL.md
[2. {skill-name}/REFERENCE.md]
[3. {skill-name}/scripts/{script}.py]
```

## Usage Examples for This Skill

**Example 1: Simple Skill**
```
User: "Create a skill for daily standup note formatting"

Analysis:
- Complexity: Simple (just formatting guidelines)
- Scripts needed: No (pure Markdown)
- References needed: No

Structure: SKILL.md only
```

**Example 2: Medium Skill**
```
User: "Create a skill for triaging customer support tickets"

Analysis:
- Complexity: Medium (needs priority rules, SLA lookup)
- Scripts needed: Maybe (if validation is complex)
- References needed: Yes (SLA table, priority matrix)

Structure: SKILL.md + REFERENCE.md + possibly scripts/
```

**Example 3: Complex Skill**
```
User: "Create a skill for processing expense reports with receipt OCR"

Analysis:
- Complexity: Complex (OCR, validation, categorization)
- Scripts needed: Yes (OCR = token-heavy, validation logic)
- References needed: Yes (expense categories, approval thresholds)

Structure: SKILL.md + scripts/ + REFERENCE.md
```

## Skill Creation Workflow

1. **Acknowledge the request**: "I'll create a {skill-name} skill for {purpose}"
2. **Ask clarifying questions** (if needed)
3. **Analyze complexity** (Simple/Medium/Complex)
4. **Determine structure** (files needed)
5. **Create folder and files**
6. **Populate with content**
7. **Add to project .claude/skills/ or personal ~/.claude/skills/**
8. **Verify with checklist**
9. **Provide usage instructions**

---

## Final Notes

This skill follows the principle: **"Add structure only when it provides clear value."**

- Start minimal (SKILL.md only)
- Add references when they prevent context bloat
- Add scripts when they save 100+ tokens per execution
- Add examples when integration is non-obvious

Remember: When the SKILL.md file becomes unwieldy, split its content into separate files and reference them. If certain contexts are mutually exclusive or rarely used together, keeping the paths separate will reduce token usage.