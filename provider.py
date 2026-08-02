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


def stream_reply(messages, system, model, api_key):
    """Send a conversation to the model, yielding the reply text as it streams in."""
    client = _get_client(api_key)
    with client.messages.stream(
        model=model,
        max_tokens=1024,
        system=system,
        messages=messages,
    ) as stream:
        yield from stream.text_stream
