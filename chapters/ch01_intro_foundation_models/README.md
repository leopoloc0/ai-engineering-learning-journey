# Chapter 1: Introduction to Building AI Applications with Foundation Models

## Overview

Foundation models are large AI models pre-trained on broad data that can be adapted to a wide variety of downstream tasks. Instead of training a model from scratch for each task (the traditional ML approach), you interact with these models through APIs, controlling their behavior via prompts.

This chapter covers the fundamental building blocks: making API calls, constructing prompts, managing conversations, and understanding the cost/quality/latency trade-offs that define AI engineering.

## Key Concepts

### 1. Foundation Models vs Traditional ML

| Aspect | Traditional ML | Foundation Models |
|--------|---------------|-------------------|
| Training | Task-specific datasets | Internet-scale data |
| Adaptation | Fine-tuning required | Prompt engineering (mostly) |
| Interface | Code/functions | Natural language API |
| Cost model | Compute at training time | Per-token at inference time |
| Iteration speed | Days/weeks | Minutes |

### 2. The API Request/Response Cycle

```
Your App → [messages + params] → Provider API → [completion + metadata] → Your App
```

Key parameters:
- **model**: Which model to use (affects quality, cost, latency)
- **messages**: The conversation history (system + user + assistant)
- **temperature**: Randomness control (0 = deterministic, 1 = creative)
- **max_tokens**: Output length limit (affects cost)

### 3. Token Economics

Tokens are the currency of LLM applications:
- 1 token ≈ 4 characters ≈ 0.75 words (English)
- You pay for both input and output tokens
- Output tokens cost 3-5x more than input tokens
- Multi-turn conversations have **quadratic** cost growth (each turn re-sends history)

### 4. Prompt Patterns

| Pattern | When to Use | Token Cost |
|---------|-------------|------------|
| Zero-shot | Simple, well-defined tasks | Low |
| Few-shot | Need specific format/behavior | Medium |
| Chain-of-thought | Multi-step reasoning | High |
| Structured output | Need parseable results | Medium |

## Implementation Details

### Files

| File | Description |
|------|-------------|
| `foundation_model_client.py` | Unified API client for OpenAI + Anthropic |
| `prompt_patterns.py` | Prompt construction patterns and templates |

### Design Decisions

1. **Provider-agnostic interface**: `FoundationModelClient` wraps both OpenAI and Anthropic behind the same API. This lets you swap providers without changing application code.

2. **Normalized responses**: `ModelResponse` gives you the same fields regardless of provider. Raw responses are preserved for debugging.

3. **Lazy initialization**: API clients aren't created until the first call, avoiding import-time errors and making testing easier.

4. **Conversation as data**: `ConversationHistory` is a pure data structure — the client doesn't manage state, giving you full control over the conversation flow.

## Usage Examples

### Simple completion
```python
from chapters.ch01.foundation_model_client import FoundationModelClient, Provider

client = FoundationModelClient(provider=Provider.OPENAI)
response = client.complete("What is a foundation model?")
print(response.content)
print(response.summary())  # tokens, latency, cost
```

### Multi-turn conversation
```python
from chapters.ch01.foundation_model_client import ConversationHistory

convo = ConversationHistory(system_prompt="You are a helpful tutor.")
convo.add_user_message("What is transfer learning?")
response = client.chat(convo)
convo.add_assistant_message(response.content)
# Continue the conversation...
```

### Prompt patterns
```python
from chapters.ch01.prompt_patterns import few_shot_prompt, Example

prompt = few_shot_prompt(
    task_description="Classify sentiment.",
    examples=[
        Example(input="Great product!", output="positive"),
        Example(input="Terrible service.", output="negative"),
    ],
    query="It was okay I guess.",
)
```

## Exercises

| Exercise | Level | What You'll Build |
|----------|-------|-------------------|
| [Basic](../../exercises/01_intro_foundation_models/exercise_basic.py) | Basic | Sentiment classifier, summarizer, conversation loop |
| [Intermediate](../../exercises/01_intro_foundation_models/exercise_intermediate.py) | Intermediate | JSON validator, retry logic, provider benchmark |
| [Advanced](../../exercises/01_intro_foundation_models/exercise_advanced.py) | Advanced | Model router, fallback chain, observability, gateway |

## Production Considerations

Things this implementation **doesn't** handle (covered in later chapters):

- **Retry with backoff**: API calls can fail. Production code needs exponential backoff.
- **Streaming**: For long responses, stream tokens as they're generated (Chapter 4).
- **Caching**: Cache identical requests to reduce cost and latency (Chapter 6).
- **Rate limiting**: Don't exceed API rate limits; queue excess requests.
- **Observability**: Log every request with latency, tokens, cost for monitoring.
- **Prompt management**: Version and A/B test prompts like you would code.
- **Safety**: Filter inputs and outputs for harmful content.

## Resources

- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)
- [Anthropic API Reference](https://docs.anthropic.com/en/docs)
- [OpenAI Tokenizer](https://platform.openai.com/tokenizer) - Visualize tokenization
- [Chip Huyen - Building LLM Applications](https://huyenchip.com/2023/04/11/llm-engineering.html)
- Paper: "Language Models are Few-Shot Learners" (Brown et al., 2020)
- Paper: "Chain-of-Thought Prompting Elicits Reasoning" (Wei et al., 2022)
