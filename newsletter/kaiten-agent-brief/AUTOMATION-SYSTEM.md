# Kaiten Agent Brief — Newsletter Automation System

## Goal
Build a simple system where one research pass produces:
- 1 newsletter issue
- 1 X thread
- 1 Instagram carousel outline
- 1 short Telegram/social post

## Best System Design
### 1. Signal Collection
**Input sources:**
- Daily AI agent / OpenClaw / automation monetization research
- Saved links / notes / examples
- Manual ideas from Alton

**How:**
- Daily cron job collects top signals
- Store candidate angles in a markdown queue or JSON file

### 2. Angle Selection
Every publishing day, select one angle using these filters:
- Has a strong money / monetization angle
- Has a practical takeaway
- Can be turned into a concrete offer or lesson
- Can be explained in one screen / short email

### 3. Draft Generation
One master issue should always follow this template:
- Hook
- What Happened
- Why It Matters
- Steal This Angle
- KAITEN Take
- Next Move

### 4. Repurposing Layer
After newsletter draft is ready, auto-generate:
- X thread version
- Instagram carousel slides
- Short CTA post

### 5. Publishing Layer
Possible tools/platforms:
- **Beehiiv** or **Substack** for newsletter
- **Typefully / Hypefury / native X** for thread scheduling
- **Canva / Figma / manual carousel workflow** for Instagram

## Recommended MVP Stack
### Option A — Fastest Manual+AI Hybrid
- Research: KAITEN daily signal review
- Drafting: Markdown files in workspace
- Newsletter publish: Beehiiv or Substack
- X publish: manually paste generated thread
- IG publish: manually turn slide outline into carousel

**Why this first:**
- Lowest friction
- No API dependency needed on day 1
- Lets us validate content before overbuilding automation

### Option B — Semi-Automated Content Pipeline
- Research -> file queue
- Generate issue markdown
- Generate repurposed assets
- Push to a shared folder / Notion / Google Doc
- Human approves and publishes

### Option C — Full Automation Later
- Scheduled research
- Draft generation
- Auto-publish to newsletter draft system
- Auto-post to X / create IG asset requests

**Do this only after the format proves itself.**

## Practical Operating Rhythm
### Daily
- Collect 3–5 monetization signals
- Pick 1 strongest angle
- Save angle headline + why it matters

### 3 times / week
- Turn best angle into full issue
- Generate X thread + IG carousel outline
- Publish / queue

### Weekly
- Review which topics got best response
- Double down on winning angles
- Convert best topics into deeper paid / service offers

## Files We Should Keep
- `issue-001.md`, `issue-002.md`, etc.
- `BIO-PROFILE.md`
- `idea-queue.md`
- `publishing-calendar.md`
- `AUTOMATION-SYSTEM.md`

## Best First Build
If the target is **speed**, do this:
1. Keep research in workspace files
2. Use KAITEN to draft every issue
3. Publish manually for now
4. Repurpose from the same master draft
5. Add tooling only after 5–10 issues

## What Good Looks Like
By week 2, the system should let us do this in under 30 minutes of human effort:
- choose angle
- review draft
- publish newsletter
- post X thread
- prepare IG carousel

## Immediate Next Steps
1. Create `idea-queue.md`
2. Create `publishing-calendar.md`
3. Draft issue 002
4. Choose Beehiiv vs Substack
5. Create final profile copy and pinned CTA
