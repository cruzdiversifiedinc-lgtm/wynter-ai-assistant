# Wynter AI Assistant

A simple command-line chatbot powered by the Anthropic Claude API.

## Setup

```
pip install -r requirements.txt
cp .env.example .env   # add your ANTHROPIC_API_KEY
python main.py
```

## Voice mode

```
python voice.py
```

Hold **SPACE** to talk, release to send. Press SPACE again while Wynter is
speaking to interrupt it. Requires `DEEPGRAM_API_KEY` and
`ELEVENLABS_API_KEY` in `.env` (see `.env.example` for where to get them).
The typed interface in `main.py` still works exactly the same — it's the
fallback and the debugging tool when voice misbehaves.

## Configuration

Set these in `.env`:

- `ANTHROPIC_API_KEY` (required) — your Anthropic API key
- `WYNTER_MODEL` (optional) — model id, defaults to `claude-sonnet-5`
- `WYNTER_SYSTEM_PROMPT` (optional) — system prompt for the assistant
- `SHOPIFY_STORE_DOMAIN` / `SHOPIFY_ACCESS_TOKEN` (optional) — enables the store-status tool
- `ROBINHOOD_MCP_TOKEN` (optional) — enables Robinhood trading via the `robinhood-trading` remote MCP server. `ROBINHOOD_MCP_URL` defaults to `https://agent.robinhood.com/mcp/trading` and rarely needs changing.
- `DEEPGRAM_API_KEY` / `ELEVENLABS_API_KEY` / `ELEVENLABS_VOICE_ID` (optional) — enables `voice.py`

See `AGENT.md` for the full build plan and what's done so far.
