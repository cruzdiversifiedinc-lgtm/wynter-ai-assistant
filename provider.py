"""Thin seam around the model provider.

Every other part of the app calls stream_reply() and never touches the
Anthropic SDK directly — this is the one place to change if the provider,
retry logic, or cost logging ever needs to change.
"""

from anthropic import Anthropic

_client = None


def _get_client(api_key):
    global _client
    if _client is None:
        _client = Anthropic(api_key=api_key)
    return _client


def send(messages, system, model, api_key, tools=None):
    """Send a conversation to the model. Streams reply text to stdout as it
    arrives, then returns the final Message (content blocks + stop_reason)
    so the caller can check whether the model wants to use a tool."""
    client = _get_client(api_key)
    with client.messages.stream(
        model=model,
        max_tokens=2048,
        system=system,
        messages=messages,
        tools=tools or [],
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
        return stream.get_final_message()
