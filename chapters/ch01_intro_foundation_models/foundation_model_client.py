"""
=============================================================================
CONCEPT: Foundation Model API Client
CHAPTER: 1 - Introduction to Building AI Applications with Foundation Models
COMPLEXITY: Basic → Intermediate
=============================================================================

WHAT THIS IMPLEMENTS:
    A unified client for interacting with foundation model APIs (OpenAI and
    Anthropic). Demonstrates the core patterns for building AI applications:
    API calls, prompt construction, response parsing, error handling, and
    basic token management.

KEY LEARNING OBJECTIVES:
    1. Understand how foundation model APIs work (request/response cycle)
    2. Learn prompt construction patterns (system vs user messages)
    3. Handle API responses and errors gracefully
    4. Compare different model providers (OpenAI vs Anthropic)
    5. Implement basic token counting and cost awareness

PRODUCTION GAPS:
    - No retry logic with exponential backoff (covered in later chapters)
    - No streaming support (covered in Chapter 4)
    - No caching layer (covered in Chapter 6)
    - No observability/logging pipeline
    - No rate limiting

RELATED CONCEPTS:
    - Chapter 2: Prompt engineering (builds on message construction here)
    - Chapter 4: Serving (streaming, latency optimization)
    - Chapter 6: Caching (avoid redundant API calls)

FURTHER READING:
    - OpenAI API docs: https://platform.openai.com/docs/api-reference
    - Anthropic API docs: https://docs.anthropic.com/en/docs
    - Chip Huyen's blog: https://huyenchip.com/2023/04/11/llm-engineering.html
=============================================================================
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from dotenv import load_dotenv

load_dotenv()


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

class Provider(Enum):
    """Supported model providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"


@dataclass
class Message:
    """A single message in a conversation.

    Foundation model APIs use a list of messages to represent a conversation.
    Each message has a *role* (system, user, assistant) and *content*.

    Why roles matter:
        - system: Sets the model's behavior/persona. Processed differently by
          models — it frames the entire conversation.
        - user: The human's input. This is what the model responds to.
        - assistant: The model's previous responses. Used for multi-turn
          conversations so the model has context of what it already said.
    """
    role: str  # "system", "user", or "assistant"
    content: str

    def to_dict(self) -> dict[str, str]:
        return {"role": self.role, "content": self.content}


@dataclass
class ModelResponse:
    """Parsed response from a foundation model API.

    Wrapping the raw API response in our own dataclass gives us:
    1. A provider-agnostic interface (same fields for OpenAI and Anthropic)
    2. Easy access to metadata we care about (tokens, latency, cost)
    3. A clean separation between API details and application logic

    In production, you'd also track: request_id, model version,
    finish_reason, and any safety/content filter results.
    """
    content: str
    model: str
    provider: Provider
    input_tokens: int
    output_tokens: int
    total_tokens: int
    latency_ms: float
    raw_response: Any = None

    @property
    def estimated_cost_usd(self) -> float:
        """Rough cost estimate based on public pricing.

        NOTE: Pricing changes frequently. These are approximate values to build
        intuition about cost. In production, use the provider's billing API or
        track actual invoices.

        Key insight from the book: cost = f(input_tokens, output_tokens).
        Output tokens are typically 3-5x more expensive than input tokens
        because generation is more compute-intensive than processing input.
        """
        # Approximate pricing per 1M tokens (as of early 2025)
        pricing: dict[str, dict[str, float]] = {
            "gpt-4o": {"input": 2.50, "output": 10.00},
            "gpt-4o-mini": {"input": 0.15, "output": 0.60},
            "gpt-3.5-turbo": {"input": 0.50, "output": 1.50},
            "claude-3-5-sonnet": {"input": 3.00, "output": 15.00},
            "claude-3-5-haiku": {"input": 0.80, "output": 4.00},
        }

        # Find matching pricing (partial match, longest key first to avoid
        # "gpt-4o" matching before "gpt-4o-mini")
        for model_key, prices in sorted(pricing.items(), key=lambda x: -len(x[0])):
            if model_key in self.model:
                input_cost = (self.input_tokens / 1_000_000) * prices["input"]
                output_cost = (self.output_tokens / 1_000_000) * prices["output"]
                return round(input_cost + output_cost, 6)

        return 0.0  # Unknown model

    def summary(self) -> str:
        """Human-readable summary of the response metadata."""
        return (
            f"Model: {self.model} | "
            f"Tokens: {self.input_tokens} in / {self.output_tokens} out | "
            f"Latency: {self.latency_ms:.0f}ms | "
            f"Est. cost: ${self.estimated_cost_usd:.6f}"
        )


@dataclass
class ConversationHistory:
    """Manages a multi-turn conversation with a foundation model.

    Key concept: Foundation models are *stateless*. Each API call is
    independent — the model doesn't remember previous interactions.
    To have a multi-turn conversation, we must send the full history
    with every request. This is why token management matters.

    Trade-off: More history = better context but higher cost and latency.
    In production, you'd implement strategies like:
    - Sliding window (keep last N messages)
    - Summarization (compress old messages)
    - Retrieval-augmented generation (fetch relevant context on demand)
    """
    system_prompt: str = ""
    messages: list[Message] = field(default_factory=list)

    def add_user_message(self, content: str) -> None:
        self.messages.append(Message(role="user", content=content))

    def add_assistant_message(self, content: str) -> None:
        self.messages.append(Message(role="assistant", content=content))

    def get_messages_for_api(self) -> list[dict[str, str]]:
        """Format messages for API consumption.

        OpenAI includes system as a message with role='system'.
        Anthropic uses a separate 'system' parameter.
        This returns the OpenAI-style format; the client adapts as needed.
        """
        msgs = []
        if self.system_prompt:
            msgs.append({"role": "system", "content": self.system_prompt})
        msgs.extend(m.to_dict() for m in self.messages)
        return msgs

    @property
    def turn_count(self) -> int:
        """Number of complete user-assistant turns."""
        return sum(1 for m in self.messages if m.role == "assistant")

    def clear(self) -> None:
        """Reset conversation while preserving the system prompt."""
        self.messages.clear()


# ---------------------------------------------------------------------------
# Foundation Model Client
# ---------------------------------------------------------------------------

class FoundationModelClient:
    """Unified client for calling foundation model APIs.

    Design decisions:
    1. Provider-agnostic interface: same methods work with OpenAI and Anthropic.
       This lets you swap providers without changing application code.
    2. Lazy initialization: API clients are created on first use, not at import.
       This avoids import-time side effects and makes testing easier.
    3. Response normalization: raw API responses are converted to ModelResponse
       so downstream code doesn't need to know about provider specifics.

    Usage:
        >>> client = FoundationModelClient(provider=Provider.OPENAI)
        >>> response = client.complete("What is a foundation model?")
        >>> print(response.content)
        >>> print(response.summary())
    """

    def __init__(
        self,
        provider: Provider = Provider.OPENAI,
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> None:
        self.provider = provider
        self.temperature = temperature
        self.max_tokens = max_tokens

        # Default models per provider
        self._default_models = {
            Provider.OPENAI: "gpt-4o-mini",
            Provider.ANTHROPIC: "claude-3-5-haiku-20241022",
        }
        self.model = model or self._default_models[provider]
        self._client: Any = None

    def _get_client(self) -> Any:
        """Lazy-initialize the API client.

        Why lazy? Two reasons:
        1. You might construct a client but never call it (e.g., in tests).
        2. API key validation happens at call time, not import time, giving
           clearer error messages.
        """
        if self._client is not None:
            return self._client

        if self.provider == Provider.OPENAI:
            from openai import OpenAI
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise EnvironmentError(
                    "OPENAI_API_KEY not set. Copy .env.example to .env and add your key."
                )
            self._client = OpenAI(api_key=api_key)

        elif self.provider == Provider.ANTHROPIC:
            from anthropic import Anthropic
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise EnvironmentError(
                    "ANTHROPIC_API_KEY not set. Copy .env.example to .env and add your key."
                )
            self._client = Anthropic(api_key=api_key)

        return self._client

    def complete(
        self,
        prompt: str,
        system_prompt: str = "",
    ) -> ModelResponse:
        """Send a single prompt and get a response.

        This is the simplest interaction pattern: one question, one answer.
        For multi-turn conversations, use `chat()` with a ConversationHistory.

        Args:
            prompt: The user's question or instruction.
            system_prompt: Optional system-level instruction that frames the
                model's behavior. Example: "You are a helpful coding assistant."

        Returns:
            ModelResponse with the model's reply and metadata.
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        return self._call_api(messages, system_prompt)

    def chat(
        self,
        conversation: ConversationHistory,
    ) -> ModelResponse:
        """Send a full conversation and get the next assistant response.

        This method doesn't modify the conversation — the caller decides
        whether to append the response. This separation of concerns makes
        it easier to implement features like response filtering or
        regeneration.
        """
        messages = conversation.get_messages_for_api()
        return self._call_api(messages, conversation.system_prompt)

    def _call_api(
        self,
        messages: list[dict[str, str]],
        system_prompt: str = "",
    ) -> ModelResponse:
        """Internal method that dispatches to the correct provider.

        Measures latency around the API call. In production, you'd also
        track this in your observability system (e.g., Datadog, Prometheus).
        """
        client = self._get_client()
        start = time.perf_counter()

        if self.provider == Provider.OPENAI:
            response = self._call_openai(client, messages)
        elif self.provider == Provider.ANTHROPIC:
            response = self._call_anthropic(client, messages, system_prompt)
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

        elapsed_ms = (time.perf_counter() - start) * 1000
        response.latency_ms = elapsed_ms
        return response

    def _call_openai(
        self,
        client: Any,
        messages: list[dict[str, str]],
    ) -> ModelResponse:
        """Call the OpenAI Chat Completions API.

        Key OpenAI concepts:
        - Messages include system role directly in the messages list
        - Response contains choices[0].message.content
        - Usage object has prompt_tokens and completion_tokens
        """
        raw = client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        return ModelResponse(
            content=raw.choices[0].message.content,
            model=raw.model,
            provider=Provider.OPENAI,
            input_tokens=raw.usage.prompt_tokens,
            output_tokens=raw.usage.completion_tokens,
            total_tokens=raw.usage.total_tokens,
            latency_ms=0,  # filled in by _call_api
            raw_response=raw,
        )

    def _call_anthropic(
        self,
        client: Any,
        messages: list[dict[str, str]],
        system_prompt: str = "",
    ) -> ModelResponse:
        """Call the Anthropic Messages API.

        Key Anthropic differences from OpenAI:
        - System prompt is a separate parameter, not a message
        - Messages must NOT include a system role
        - Response has content[0].text
        - Usage has input_tokens and output_tokens
        """
        # Filter out system messages — Anthropic takes system separately
        non_system = [m for m in messages if m["role"] != "system"]

        # Extract system prompt from messages if not provided directly
        if not system_prompt:
            system_msgs = [m for m in messages if m["role"] == "system"]
            if system_msgs:
                system_prompt = system_msgs[0]["content"]

        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": non_system,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        if system_prompt:
            kwargs["system"] = system_prompt

        raw = client.messages.create(**kwargs)
        return ModelResponse(
            content=raw.content[0].text,
            model=raw.model,
            provider=Provider.ANTHROPIC,
            input_tokens=raw.usage.input_tokens,
            output_tokens=raw.usage.output_tokens,
            total_tokens=raw.usage.input_tokens + raw.usage.output_tokens,
            latency_ms=0,  # filled in by _call_api
            raw_response=raw,
        )


# ---------------------------------------------------------------------------
# Convenience functions
# ---------------------------------------------------------------------------

def compare_models(
    prompt: str,
    system_prompt: str = "",
    providers: list[Provider] | None = None,
) -> list[ModelResponse]:
    """Send the same prompt to multiple providers and compare results.

    This is a key practice in AI engineering: always benchmark across models.
    Different models have different strengths:
    - Speed vs quality trade-offs
    - Cost differences (10x+ between model tiers)
    - Different failure modes and biases

    Returns:
        List of ModelResponse objects, one per provider.
    """
    if providers is None:
        providers = [Provider.OPENAI, Provider.ANTHROPIC]

    responses = []
    for provider in providers:
        try:
            client = FoundationModelClient(provider=provider)
            response = client.complete(prompt, system_prompt=system_prompt)
            responses.append(response)
        except Exception as e:
            print(f"[{provider.value}] Error: {e}")

    return responses


def count_tokens_openai(text: str, model: str = "gpt-4o-mini") -> int:
    """Count tokens for a given text using tiktoken.

    Why token counting matters:
    1. Cost control: you pay per token
    2. Context window limits: models have max token limits
    3. Prompt design: knowing token counts helps you fit more useful
       information into the context window

    Common surprise: tokens != words. "chatbot" is 1 token, but
    "ChatBot" is 2 tokens. Whitespace and punctuation matter.

    Rule of thumb: 1 token ≈ 4 characters in English, or ≈ 0.75 words.
    """
    import tiktoken

    encoding = tiktoken.encoding_for_model(model)
    return len(encoding.encode(text))


# ---------------------------------------------------------------------------
# Example usage
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 70)
    print("Chapter 1: Foundation Model Client Demo")
    print("=" * 70)

    # --- Demo 1: Simple completion ---
    print("\n--- Demo 1: Single completion ---")
    try:
        client = FoundationModelClient(
            provider=Provider.OPENAI,
            model="gpt-4o-mini",
            temperature=0.7,
        )
        response = client.complete(
            prompt="In 2-3 sentences, explain what a foundation model is.",
            system_prompt="You are a concise AI educator.",
        )
        print(f"Response: {response.content}")
        print(f"Metadata: {response.summary()}")
    except Exception as e:
        print(f"Skipped (set OPENAI_API_KEY to run): {e}")

    # --- Demo 2: Token counting ---
    print("\n--- Demo 2: Token counting ---")
    sample_texts = [
        "Hello, world!",
        "What is a foundation model and how does it work?",
        "The quick brown fox jumps over the lazy dog. " * 10,
    ]
    for text in sample_texts:
        tokens = count_tokens_openai(text)
        ratio = len(text) / tokens
        print(f"  '{text[:50]}...' → {tokens} tokens ({ratio:.1f} chars/token)")

    # --- Demo 3: Multi-turn conversation ---
    print("\n--- Demo 3: Multi-turn conversation ---")
    try:
        client = FoundationModelClient(provider=Provider.OPENAI)
        convo = ConversationHistory(
            system_prompt="You are a helpful AI tutor teaching about foundation models. "
            "Keep responses under 3 sentences."
        )

        questions = [
            "What is a foundation model?",
            "How is it different from a traditional ML model?",
            "Give me one real-world example.",
        ]

        for q in questions:
            convo.add_user_message(q)
            response = client.chat(convo)
            convo.add_assistant_message(response.content)
            print(f"\nUser: {q}")
            print(f"Assistant: {response.content}")
            print(f"  ({response.summary()})")

        print(f"\nTotal turns: {convo.turn_count}")
    except Exception as e:
        print(f"Skipped (set OPENAI_API_KEY to run): {e}")

    # --- Demo 4: Compare providers ---
    print("\n--- Demo 4: Provider comparison ---")
    try:
        responses = compare_models(
            prompt="What are the three most important properties of foundation models? "
            "Answer in exactly 3 bullet points.",
            system_prompt="Be precise and technical.",
        )
        for r in responses:
            print(f"\n[{r.provider.value}] {r.model}:")
            print(f"  {r.content[:200]}...")
            print(f"  {r.summary()}")
    except Exception as e:
        print(f"Skipped: {e}")
