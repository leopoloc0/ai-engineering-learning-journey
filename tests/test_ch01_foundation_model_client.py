"""
Tests for Chapter 1: Foundation Model Client

These tests validate the data structures and prompt patterns WITHOUT
requiring API keys. API-dependent tests are marked with pytest.mark.skip
and can be enabled when keys are available.

Run with: pytest tests/test_ch01_foundation_model_client.py -v
"""

from __future__ import annotations

import json

import pytest

from chapters.ch01_intro_foundation_models.foundation_model_client import (
    ConversationHistory,
    Message,
    ModelResponse,
    Provider,
)
from chapters.ch01_intro_foundation_models.prompt_patterns import (
    Example,
    PromptTemplate,
    build_context_prompt,
    chain_of_thought_prompt,
    few_shot_prompt,
    get_system_prompt,
    structured_output_prompt,
    zero_shot_prompt,
)


# ===========================================================================
# Tests: Message
# ===========================================================================


class TestMessage:
    def test_create_user_message(self) -> None:
        msg = Message(role="user", content="Hello")
        assert msg.role == "user"
        assert msg.content == "Hello"

    def test_to_dict(self) -> None:
        msg = Message(role="assistant", content="Hi there")
        d = msg.to_dict()
        assert d == {"role": "assistant", "content": "Hi there"}

    def test_system_message(self) -> None:
        msg = Message(role="system", content="You are helpful.")
        assert msg.to_dict()["role"] == "system"


# ===========================================================================
# Tests: ModelResponse
# ===========================================================================


class TestModelResponse:
    def _make_response(self, **kwargs) -> ModelResponse:
        defaults = {
            "content": "test response",
            "model": "gpt-4o-mini",
            "provider": Provider.OPENAI,
            "input_tokens": 100,
            "output_tokens": 50,
            "total_tokens": 150,
            "latency_ms": 500.0,
        }
        defaults.update(kwargs)
        return ModelResponse(**defaults)

    def test_basic_creation(self) -> None:
        r = self._make_response()
        assert r.content == "test response"
        assert r.model == "gpt-4o-mini"
        assert r.total_tokens == 150

    def test_estimated_cost_known_model(self) -> None:
        r = self._make_response(model="gpt-4o-mini", input_tokens=1000, output_tokens=500)
        cost = r.estimated_cost_usd
        # gpt-4o-mini: $0.15/1M input, $0.60/1M output
        expected = (1000 / 1_000_000) * 0.15 + (500 / 1_000_000) * 0.60
        assert abs(cost - expected) < 1e-8

    def test_estimated_cost_unknown_model(self) -> None:
        r = self._make_response(model="unknown-model-v1")
        assert r.estimated_cost_usd == 0.0

    def test_summary_format(self) -> None:
        r = self._make_response()
        summary = r.summary()
        assert "gpt-4o-mini" in summary
        assert "100 in" in summary
        assert "50 out" in summary
        assert "500ms" in summary


# ===========================================================================
# Tests: ConversationHistory
# ===========================================================================


class TestConversationHistory:
    def test_empty_conversation(self) -> None:
        convo = ConversationHistory()
        assert convo.turn_count == 0
        assert convo.get_messages_for_api() == []

    def test_with_system_prompt(self) -> None:
        convo = ConversationHistory(system_prompt="Be helpful.")
        msgs = convo.get_messages_for_api()
        assert len(msgs) == 1
        assert msgs[0]["role"] == "system"
        assert msgs[0]["content"] == "Be helpful."

    def test_add_messages(self) -> None:
        convo = ConversationHistory()
        convo.add_user_message("Hello")
        convo.add_assistant_message("Hi!")
        assert convo.turn_count == 1
        assert len(convo.messages) == 2

    def test_turn_count(self) -> None:
        convo = ConversationHistory()
        convo.add_user_message("Q1")
        convo.add_assistant_message("A1")
        convo.add_user_message("Q2")
        convo.add_assistant_message("A2")
        assert convo.turn_count == 2

    def test_get_messages_for_api_order(self) -> None:
        convo = ConversationHistory(system_prompt="System")
        convo.add_user_message("User1")
        convo.add_assistant_message("Asst1")
        msgs = convo.get_messages_for_api()
        assert [m["role"] for m in msgs] == ["system", "user", "assistant"]

    def test_clear(self) -> None:
        convo = ConversationHistory(system_prompt="Keep this")
        convo.add_user_message("Hello")
        convo.add_assistant_message("Hi!")
        convo.clear()
        assert len(convo.messages) == 0
        assert convo.system_prompt == "Keep this"


# ===========================================================================
# Tests: PromptTemplate
# ===========================================================================


class TestPromptTemplate:
    def test_basic_render(self) -> None:
        tpl = PromptTemplate(
            template="Translate '{text}' to {language}.",
            variables=["text", "language"],
        )
        result = tpl.render(text="Hello", language="Spanish")
        assert result == "Translate 'Hello' to Spanish."

    def test_missing_variable_raises(self) -> None:
        tpl = PromptTemplate(
            template="Say {greeting} to {name}.",
            variables=["greeting", "name"],
        )
        with pytest.raises(ValueError, match="Missing required variables"):
            tpl.render(greeting="Hello")


# ===========================================================================
# Tests: Prompt Patterns
# ===========================================================================


class TestZeroShotPrompt:
    def test_without_context(self) -> None:
        prompt = zero_shot_prompt(task="Classify sentiment.")
        assert "Task: Classify sentiment." in prompt

    def test_with_context(self) -> None:
        prompt = zero_shot_prompt(
            task="Classify sentiment.",
            context="The movie was great!",
        )
        assert "Context:" in prompt
        assert "Task:" in prompt


class TestFewShotPrompt:
    def test_includes_examples(self) -> None:
        examples = [
            Example(input="Great!", output="positive"),
            Example(input="Terrible.", output="negative"),
        ]
        prompt = few_shot_prompt(
            task_description="Classify sentiment.",
            examples=examples,
            query="It was okay.",
        )
        assert "Example 1:" in prompt
        assert "Example 2:" in prompt
        assert "Input: Great!" in prompt
        assert "Output: positive" in prompt
        assert "Input: It was okay." in prompt

    def test_ends_with_output_marker(self) -> None:
        prompt = few_shot_prompt(
            task_description="Test",
            examples=[Example(input="a", output="b")],
            query="c",
        )
        assert prompt.strip().endswith("Output:")


class TestChainOfThoughtPrompt:
    def test_with_examples(self) -> None:
        prompt = chain_of_thought_prompt("What is 5+3?", include_examples=True)
        assert "step by step" in prompt.lower()
        assert "Example:" in prompt

    def test_without_examples(self) -> None:
        prompt = chain_of_thought_prompt("What is 5+3?", include_examples=False)
        assert "Example:" not in prompt
        assert "step by step" in prompt.lower()


class TestStructuredOutputPrompt:
    def test_includes_schema(self) -> None:
        schema = {"name": "string", "score": "float"}
        prompt = structured_output_prompt(
            task="Extract data.",
            output_schema=schema,
            input_data="Some text.",
        )
        assert '"name"' in prompt
        assert '"score"' in prompt
        assert "JSON" in prompt

    def test_includes_input(self) -> None:
        prompt = structured_output_prompt(
            task="Test",
            output_schema={},
            input_data="My input data",
        )
        assert "My input data" in prompt


class TestBuildContextPrompt:
    def test_includes_sources(self) -> None:
        prompt = build_context_prompt(
            question="What is X?",
            context_chunks=["X is a thing.", "X does stuff."],
        )
        assert "[Source 1]" in prompt
        assert "[Source 2]" in prompt
        assert "What is X?" in prompt

    def test_respects_max_chars(self) -> None:
        long_chunk = "A" * 3000
        prompt = build_context_prompt(
            question="Q?",
            context_chunks=[long_chunk, "Second chunk"],
            max_context_chars=3000,
        )
        assert "[Source 1]" in prompt
        assert "Second chunk" not in prompt

    def test_empty_context(self) -> None:
        prompt = build_context_prompt(question="Q?", context_chunks=[])
        assert "Q?" in prompt


class TestGetSystemPrompt:
    def test_known_role(self) -> None:
        prompt = get_system_prompt("code_reviewer")
        assert "code reviewer" in prompt.lower()

    def test_unknown_role_uses_default(self) -> None:
        prompt = get_system_prompt("nonexistent_role")
        assert "helpful assistant" in prompt.lower()

    def test_custom_instructions_appended(self) -> None:
        prompt = get_system_prompt("educator", custom_instructions="Focus on Python.")
        assert "educator" in prompt.lower()
        assert "Focus on Python" in prompt


# ===========================================================================
# Tests: Provider enum
# ===========================================================================


class TestProvider:
    def test_values(self) -> None:
        assert Provider.OPENAI.value == "openai"
        assert Provider.ANTHROPIC.value == "anthropic"


# ===========================================================================
# Marker for API-dependent tests (skip by default)
# ===========================================================================

@pytest.mark.skip(reason="Requires OPENAI_API_KEY - enable manually")
class TestOpenAIIntegration:
    """Integration tests that require a live OpenAI API key."""

    def test_simple_completion(self) -> None:
        from chapters.ch01_intro_foundation_models.foundation_model_client import (
            FoundationModelClient,
        )
        client = FoundationModelClient(provider=Provider.OPENAI, model="gpt-4o-mini")
        response = client.complete("Say 'hello' and nothing else.")
        assert "hello" in response.content.lower()
        assert response.input_tokens > 0
        assert response.output_tokens > 0

    def test_token_counting(self) -> None:
        from chapters.ch01_intro_foundation_models.foundation_model_client import (
            count_tokens_openai,
        )
        count = count_tokens_openai("Hello, world!")
        assert count > 0
        assert isinstance(count, int)
