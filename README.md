# Wynter AI Assistant

A simple command-line chatbot powered by the Anthropic Claude API.

## Setup

```
pip install -r requirements.txt
cp .env.example .env   # add your ANTHROPIC_API_KEY
python main.py
```

## Configuration

Set these in `.env`:

- `ANTHROPIC_API_KEY` (required) — your Anthropic API key
- `WYNTER_MODEL` (optional) — model id, defaults to `claude-sonnet-5`
- `WYNTER_SYSTEM_PROMPT` (optional) — system prompt for the assistant
