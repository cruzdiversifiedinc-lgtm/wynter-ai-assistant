# Wynter — Agent Spec

Single source of truth for what we're building and why. Read this before touching any tier.

## Identity

- **Name:** Wynter
- **One-line purpose:** A voice-first business assistant that automates the busywork, helps with marketing and sales, and tracks progress toward $1M in business revenue.
- **Who it's for:** Just Wesley, for now.
- **Personality/tone:** Warm, funny, playful, plain-spoken. Never stiff or corporate. Brief over verbose.

## First three capabilities (v1 tools)

Wesley's actual goal was "run my business with automation/AI agents, do my marketing and generate sales, help me make money until I hit $1M." Translated into three concrete, buildable first tools:

1. **Business status check** — pull current state from the Shopify store (Gear & Grit) and monday.com boards (JenerationX Realty and related boards) on request.
2. **Marketing & sales help** — draft outreach/campaigns, and diagnose sales-funnel problems (e.g. traffic vs. conversion issues like the one found in Gear & Grit's analytics).
3. **Revenue tracking toward $1M** — surface business financials and progress against the $1M goal.

These are the first tools built in Tier 2. More get added over time as one-off, self-contained additions to the tool registry — never by editing the core loop.

## Stack

- **Language/runtime:** Python (already in this repo — `main.py`, `requirements.txt`).
- **Model provider:** Anthropic Claude, via the official SDK, kept behind a thin provider seam.
- **Model:** `claude-sonnet-5`.
- **Repo:** this one (`wynter-ai-assistant`).

## Where it runs

- **Target:** an always-on machine, not laptop-only — noted now so Tier 5 (the heartbeat) gets designed to relocate cleanly rather than laptop-first-only. Development and early tiers can still run locally.

## Voice and boundaries

- **How Wesley talks to it:** Text first (Tier 1–2). Push-to-talk once the brain is solid (Tier 3). Long-term target: open-mic wake word **"Hello Wynter."** Wake word comes only after push-to-talk is proven reliable — never skip straight to open mic.
- **Never without asking first (hard confirmation gate, built in Tier 6):**
  - Sending a message on Wesley's behalf
  - Spending money
  - Deleting data
  - Changing a setting
- **Proactive behavior:** Yes — Wynter can reach out first (reminders, noticing things), but quiet by default. It earns interruptions; it doesn't assume them. Built in Tier 5.

## Build discipline

One shared agent core, many ways in and out. Text, voice, and heartbeat-triggered turns all flow through the same brain — never fork the agent logic for voice. Build and verify each tier before starting the next:

- [x] Tier 1 — text conversation loop
- [~] Tier 2 — tools (business status, marketing help, revenue tracking)
  - [x] Tool registry + agentic loop (multi-tool-call turns) in place
  - [x] `get_shopify_sales_status` — orders/revenue/AOV over a period
  - [ ] monday.com business status tool (JenerationX boards) — skipped for now, revisit later
  - [ ] Marketing & sales help tool
  - [ ] Revenue tracking toward $1M goal
- [~] Tier 3 — voice in/out (push-to-talk first)
  - [x] `voice.py` entry point, wraps agent.py — brain/tools unchanged
  - [x] `stt.py` — Deepgram speech-to-text
  - [x] `tts.py` — ElevenLabs text-to-speech (v1: not sentence-streamed, plays after full synthesis — streaming playback is a good follow-up once this is proven)
  - [x] `audio_io.py` — push-to-talk capture (hold SPACE) + interruptible playback (barge-in stops speech and returns to listening)
  - [ ] **Not yet verified with real hardware** — built in a sandbox with no mic/speaker; Wesley is the first real test
- [ ] Tier 4 — durable memory across restarts
- [ ] Tier 5 — heartbeat (proactive, quiet by default)
- [ ] Tier 6 — safety rails (confirmation gate, prompt-injection posture, config, audit log, kill switch)
