---
name: linkedin-poster
description: Draft engaging LinkedIn posts about business accomplishments, automation wins, and milestones. Creates HITL approval requests with multiple post variations for lead generation and professional branding.
user-invocable: true
---

# LinkedIn Poster

Generate professional LinkedIn content to showcase business accomplishments, build brand presence, and generate sales leads through strategic social media engagement.

## Instructions

### Step 1: Analyze Recent Accomplishments
Find completed tasks from the past 7 days:

```
Use Glob: "Done/*.md"
```

For each file, read and identify:
- **Client Wins**: Successful projects, satisfied clients, testimonials
- **Automation Achievements**: Time saved, efficiency gains, innovative solutions
- **Milestones**: Revenue targets, project completions, business growth
- **Technical Innovations**: New tools, methodologies, problem-solving
- **Community Value**: Lessons learned, insights to share

Filter for share-worthy accomplishments:
- Has clear business value or impact
- Demonstrates expertise or capability
- Provides value to LinkedIn audience
- Aligns with personal/business brand
- Not confidential or client-sensitive

### Step 2: Select Top Accomplishment
From analyzed tasks, identify the most compelling story:
- **Impact**: Quantifiable results (time saved, revenue generated, problems solved)
- **Relevance**: Aligns with target audience interests
- **Uniqueness**: Novel approach or impressive outcome
- **Teachable**: Contains insight others can learn from

If multiple strong candidates, prioritize:
1. Client wins with measurable results
2. Automation achievements with time/cost savings
3. Technical innovations solving common problems
4. Business milestones (revenue, growth, certifications)

### Step 3: Draft Post Variations
Create 3 LinkedIn post variations for the selected accomplishment. See [REFERENCE.md](REFERENCE.md) for detailed templates and best practices.

Each variation must include:
- **Hook** (first 1-2 lines): Capture attention, spark curiosity
- **Body** (3-5 short paragraphs): Tell the story, provide value
- **Call-to-Action**: Encourage engagement (comment, DM, share)

**Variation 1: Professional**
- Formal tone, industry terminology
- Focus on business value and ROI
- Target: Executives, decision-makers, enterprise clients

**Variation 2: Casual/Storytelling**
- Conversational tone, personal narrative
- Focus on journey, challenges, lessons learned
- Target: Peers, fellow entrepreneurs, community builders

**Variation 3: Technical/Educational**
- Technical depth, implementation details
- Focus on methodology, tools, problem-solving
- Target: Developers, technical professionals, learners

### Step 4: Add LinkedIn Best Practices
For each variation, include:
- **Optimal Length**: 1,300-2,000 characters (ideal engagement range)
- **Formatting**: Line breaks every 2-3 lines for readability
- **Hashtags**: 3-5 relevant hashtags at the end
- **Emojis**: 2-3 tasteful emojis for visual interest (optional)
- **Engagement Prompt**: Question or invitation to comment

### Step 5: Create HITL Approval Request
Generate approval document with all three variations:

Create Pending_Approval directory if needed:
```bash
mkdir -p Pending_Approval
```

Use Write tool to create:
```
File: Pending_Approval/LinkedIn-Post-[YYYY-MM-DD-HHMM].md
```

**Approval Request Format:**
```markdown
# LinkedIn Post Approval Request

**Generated:** [Timestamp]
**Based on Accomplishment:** [Task name from Done/]
**Impact:** [Quantified result - e.g., "Saved 5 hours/week" or "Generated $2,500 revenue"]

---

## 🎯 Posting Guidance

**Optimal Posting Times:**
- Tuesday-Thursday: 9-11 AM or 12-1 PM
- Avoid: Weekends, early mornings, late evenings

**Recommended:** [Specific day/time based on current date]

**Hashtag Strategy:**
Use 3-5 from: #Automation #Productivity #Entrepreneurship #TechSolutions #BusinessGrowth #AITools #Freelancing #DigitalTransformation

---

## ✅ Variation 1: Professional

**Target Audience:** Executives, Decision-Makers, Enterprise Clients
**Tone:** Formal, Business-Focused

[Professional post content]

**Character Count:** [count]
**Estimated Reach:** High (executives, C-suite)
**Best For:** Attracting high-value clients, establishing authority

---

## ✅ Variation 2: Casual/Storytelling

**Target Audience:** Peers, Entrepreneurs, Community
**Tone:** Conversational, Personal

[Casual post content]

**Character Count:** [count]
**Estimated Reach:** High (broad appeal, relatable)
**Best For:** Building community, encouraging engagement

---

## ✅ Variation 3: Technical/Educational

**Target Audience:** Developers, Technical Professionals
**Tone:** Technical, Educational

[Technical post content]

**Character Count:** [count]
**Estimated Reach:** Medium (niche audience, high quality)
**Best For:** Demonstrating expertise, attracting technical clients

---

## 📋 Approval Instructions

1. **Review** all three variations
2. **Choose** your preferred variation (or request edits)
3. **Move** this file to `/Approved/` folder to proceed
4. **OR Move** to `/Rejected/` if not posting

**Next Steps After Approval:**
- Copy chosen variation to LinkedIn
- Post during recommended time window
- Monitor engagement for first 2 hours
- Respond to comments within 24 hours

---

*Generated by AI Employee - LinkedIn Poster Skill*
```

### Step 6: Update Dashboard
Use Edit tool to update dashboard.md:
```
Add to Recent Activity:
- [YYYY-MM-DD HH:MM] Created: LinkedIn post draft awaiting approval (based on [accomplishment])
```

### Step 7: Create Log Entry
Append to today's log file in `Logs/YYYY-MM-DD.md`:

```markdown
## HH:MM:SS - LinkedIn Post Drafted

**Type:** Social Media Content Generation
**Accomplishment Featured:** [Task name]
**Impact:** [Quantified result]
**Variations Created:** 3 (Professional, Casual, Technical)
**Approval File:** Pending_Approval/LinkedIn-Post-YYYY-MM-DD-HHMM.md
**Status:** ⏳ Awaiting Approval
```

### Step 8: Report Results
Provide summary to user:

```
✅ LinkedIn Post Draft Created

📝 Based on: [Accomplishment name]
💡 Impact: [Quantified result]
📊 Variations: 3 styles (Professional, Casual, Technical)
📁 Saved to: Pending_Approval/LinkedIn-Post-[YYYY-MM-DD-HHMM].md

🎯 Recommended Posting Time: [Day] at [Time]

Next Steps:
1. Review all three variations in Pending_Approval/
2. Choose your preferred style
3. Move file to /Approved/ to proceed
4. Copy chosen variation and post to LinkedIn

Engagement Tips:
- Respond to comments within first 2 hours
- Ask a follow-up question in comments to spark discussion
- Share in relevant LinkedIn groups for wider reach
```

## Usage Patterns

**Weekly Posting (Recommended):**
Run every Monday to draft posts from previous week's accomplishments:
```bash
claude --skill linkedin-poster
```

**Bi-Weekly Posting:**
Run every other Monday for less frequent but higher-quality content.

**Event-Driven:**
Run immediately after significant accomplishments (big client win, major milestone).

## Safety Rules

- **Never share confidential client information** without explicit permission
- **Quantify results honestly** - never exaggerate or fabricate numbers
- **Respect client privacy** - use "Client ABC" instead of real names unless approved
- **Check for sensitive data** - no pricing, proprietary methods, or trade secrets
- **Maintain professionalism** - avoid controversial topics or negative content
- If no share-worthy accomplishments found in Done/, report: "No LinkedIn-worthy accomplishments found in past 7 days"

## LinkedIn Best Practices

For detailed LinkedIn strategy, content templates, and engagement tactics, see [REFERENCE.md](REFERENCE.md).

Key principles:
- **Lead with value**: What can your audience learn or gain?
- **Show, don't tell**: Use specific examples and results
- **Engage authentically**: Ask questions, respond to comments
- **Be consistent**: Post weekly or bi-weekly, not sporadically
- **Track performance**: Note which variation types get best engagement

## Tools Required

- **Glob**: Find Done/*.md files
- **Read**: Analyze task contents
- **Write**: Create approval request in Pending_Approval/
- **Edit**: Update dashboard.md and log files
- **Bash**: Create directories if needed

## Success Criteria

- ✅ Accomplishment identified from Done/ folder
- ✅ Impact quantified with specific metrics
- ✅ 3 distinct post variations created
- ✅ Each variation 1,300-2,000 characters
- ✅ Posting guidance included (timing, hashtags)
- ✅ Approval request saved to Pending_Approval/
- ✅ Dashboard and log updated
- ✅ Clear next steps provided to user

---

*Silver Tier Feature: Demonstrates social media automation and lead generation capabilities.*
