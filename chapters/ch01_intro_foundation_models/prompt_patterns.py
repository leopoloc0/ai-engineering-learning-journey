"""
=============================================================================
CONCEPT: Prompt Construction Patterns
CHAPTER: 1 - Introduction to Building AI Applications with Foundation Models
COMPLEXITY: Basic → Intermediate
=============================================================================

WHAT THIS IMPLEMENTS:
    Common prompt patterns for working with foundation models. These are
    the building blocks you'll use in every AI application. Understanding
    these patterns is essential before diving into prompt engineering
    (Chapter 2).

KEY LEARNING OBJECTIVES:
    1. Understand the anatomy of a good prompt
    2. Learn common prompt patterns (zero-shot, few-shot, chain-of-thought)
    3. See how structured output can be requested and parsed
    4. Build intuition for when to use which pattern

PRODUCTION GAPS:
    - No prompt versioning or management system
    - No A/B testing framework for prompts
    - No evaluation metrics for prompt quality

RELATED CONCEPTS:
    - Chapter 2: Prompt Engineering (deep dive into optimization)
    - Chapter 3: Evaluation (measuring prompt effectiveness)

FURTHER READING:
    - "Language Models are Few-Shot Learners" (Brown et al., 2020)
    - "Chain-of-Thought Prompting" (Wei et al., 2022)
=============================================================================
"""

from __future__ import annotations

import json
from dataclasses import dataclass


@dataclass
class PromptTemplate:
    """A reusable prompt template with variable substitution.

    Why templates matter:
    In production, prompts are not hardcoded strings. They're versioned,
    tested, and parameterized — much like database queries or API schemas.
    This class provides a minimal template system.

    Usage:
        >>> template = PromptTemplate(
        ...     template="Translate '{text}' to {language}.",
        ...     variables=["text", "language"],
        ... )
        >>> prompt = template.render(text="Hello", language="Spanish")
        >>> print(prompt)
        Translate 'Hello' to Spanish.
    """
    template: str
    variables: list[str]
    description: str = ""

    def render(self, **kwargs: str) -> str:
        """Render the template with provided variables.

        Raises:
            ValueError: If required variables are missing.
        """
        missing = set(self.variables) - set(kwargs.keys())
        if missing:
            raise ValueError(f"Missing required variables: {missing}")
        return self.template.format(**kwargs)


# ---------------------------------------------------------------------------
# Pattern 1: Zero-Shot Prompting
# ---------------------------------------------------------------------------

def zero_shot_prompt(task: str, context: str = "") -> str:
    """Construct a zero-shot prompt.

    Zero-shot = no examples provided. The model relies entirely on its
    pre-training knowledge.

    When to use:
    - Simple, well-defined tasks (classification, extraction)
    - The task is common enough that the model "knows" how to do it
    - You want to minimize token usage (no examples = fewer tokens)

    When NOT to use:
    - Complex or domain-specific tasks
    - When you need a specific output format
    - When the model's default behavior isn't good enough
    """
    parts = []
    if context:
        parts.append(f"Context: {context}")
    parts.append(f"Task: {task}")
    return "\n\n".join(parts)


# ---------------------------------------------------------------------------
# Pattern 2: Few-Shot Prompting
# ---------------------------------------------------------------------------

@dataclass
class Example:
    """An input-output example for few-shot prompting."""
    input: str
    output: str


def few_shot_prompt(
    task_description: str,
    examples: list[Example],
    query: str,
) -> str:
    """Construct a few-shot prompt with examples.

    Few-shot = provide examples so the model learns the pattern.

    Key insight from the book: The number and quality of examples matter
    more than you'd think:
    - 1-3 examples: Usually enough for simple tasks
    - 5+ examples: For complex patterns or specific formats
    - Example selection: Choose diverse, representative examples
    - Example order: Can affect output (recency bias)

    When to use:
    - You need a specific output format
    - The task is domain-specific
    - Zero-shot results aren't consistent enough

    Trade-off: More examples = better quality but higher token cost.
    A 5-example prompt for classification might cost 3x more per call
    than a zero-shot prompt.
    """
    parts = [task_description, ""]

    for i, ex in enumerate(examples, 1):
        parts.append(f"Example {i}:")
        parts.append(f"Input: {ex.input}")
        parts.append(f"Output: {ex.output}")
        parts.append("")

    parts.append(f"Now, complete this:")
    parts.append(f"Input: {query}")
    parts.append(f"Output:")

    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Pattern 3: Chain-of-Thought (CoT) Prompting
# ---------------------------------------------------------------------------

def chain_of_thought_prompt(
    question: str,
    include_examples: bool = True,
) -> str:
    """Construct a chain-of-thought prompt.

    Chain-of-thought = ask the model to show its reasoning steps.

    Why it works:
    - Forces the model to decompose complex problems
    - Reduces errors on multi-step reasoning tasks
    - Makes the model's logic auditable (you can check each step)

    Key finding (Wei et al., 2022): CoT improves performance primarily
    on tasks requiring arithmetic, commonsense, or symbolic reasoning.
    It doesn't help much for simple factual recall.

    Trade-off: CoT uses more output tokens (the reasoning steps),
    which means higher latency and cost. Only use it when the
    reasoning actually helps.
    """
    parts = []

    if include_examples:
        parts.append("I'll solve problems step by step.\n")
        parts.append("Example:")
        parts.append("Question: If a store has 25 apples and sells 60% of them, "
                      "how many are left?")
        parts.append("Let me think step by step:")
        parts.append("1. Total apples: 25")
        parts.append("2. Apples sold: 25 × 0.60 = 15")
        parts.append("3. Apples remaining: 25 - 15 = 10")
        parts.append("Answer: 10 apples\n")

    parts.append(f"Question: {question}")
    parts.append("Let me think step by step:")

    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Pattern 4: Structured Output
# ---------------------------------------------------------------------------

def structured_output_prompt(
    task: str,
    output_schema: dict,
    input_data: str,
) -> str:
    """Construct a prompt requesting structured (JSON) output.

    Getting structured output from language models is one of the most
    practical patterns in AI engineering. It bridges the gap between
    natural language and application code.

    Approaches (from least to most reliable):
    1. Ask nicely in the prompt ("respond in JSON") — works ~80% of time
    2. Provide a schema in the prompt — works ~90% of time
    3. Use the API's JSON mode (OpenAI) — works ~99% of time
    4. Use function calling / tool use — most reliable

    This function implements approach #2. In production, you'd combine
    it with JSON mode or function calling for reliability.

    Common pitfall: Models sometimes add markdown code fences (```json)
    around the output. Always strip those before parsing.
    """
    schema_str = json.dumps(output_schema, indent=2)

    return f"""Task: {task}

Input: {input_data}

Respond with a JSON object matching this schema exactly:
{schema_str}

Important:
- Return ONLY the JSON object, no other text
- Ensure all required fields are present
- Use the exact field names shown in the schema"""


# ---------------------------------------------------------------------------
# Pattern 5: Role-Based System Prompts
# ---------------------------------------------------------------------------

# Common system prompt patterns used in production applications
SYSTEM_PROMPTS: dict[str, str] = {
    "concise_assistant": (
        "You are a helpful assistant. Provide clear, concise answers. "
        "If you're unsure about something, say so."
    ),
    "code_reviewer": (
        "You are an expert code reviewer. Analyze code for bugs, security issues, "
        "performance problems, and style. Be specific and constructive. "
        "Always suggest improvements, never just criticize."
    ),
    "data_extractor": (
        "You are a data extraction system. Extract structured information from "
        "unstructured text. Return only the requested data in the specified format. "
        "If information is not found, use null. Never fabricate data."
    ),
    "educator": (
        "You are a patient, thorough educator. Explain concepts clearly using "
        "analogies and examples. Start with simple explanations and add complexity "
        "as needed. Check understanding before moving to advanced topics."
    ),
}


def get_system_prompt(role: str, custom_instructions: str = "") -> str:
    """Get a system prompt for a given role, optionally with custom additions.

    System prompt design is an underappreciated skill. A good system prompt:
    1. Defines the role and expertise clearly
    2. Sets boundaries (what the model should NOT do)
    3. Specifies output format preferences
    4. Includes safety guardrails where needed

    In production, system prompts are typically stored in a configuration
    system (not hardcoded) and versioned alongside the application.
    """
    base = SYSTEM_PROMPTS.get(role, SYSTEM_PROMPTS["concise_assistant"])
    if custom_instructions:
        return f"{base}\n\nAdditional instructions: {custom_instructions}"
    return base


# ---------------------------------------------------------------------------
# Utility: Prompt construction helpers
# ---------------------------------------------------------------------------

def build_context_prompt(
    question: str,
    context_chunks: list[str],
    max_context_chars: int = 4000,
) -> str:
    """Build a prompt with retrieved context (basic RAG pattern).

    This is a preview of Retrieval-Augmented Generation (RAG), covered
    in depth in later chapters. The core idea: instead of relying solely
    on the model's training data, provide relevant documents as context.

    Key design decisions:
    - Context goes BEFORE the question (models attend more to earlier text)
    - Numbered chunks help the model reference specific sources
    - Character limit prevents exceeding context window
    - Explicit instruction to only use provided context reduces hallucination

    Args:
        question: The user's question.
        context_chunks: Relevant text passages retrieved from a knowledge base.
        max_context_chars: Maximum total characters of context to include.
    """
    # Truncate context to fit within limits
    included_chunks = []
    total_chars = 0
    for chunk in context_chunks:
        if total_chars + len(chunk) > max_context_chars:
            break
        included_chunks.append(chunk)
        total_chars += len(chunk)

    context_section = "\n\n".join(
        f"[Source {i+1}]: {chunk}"
        for i, chunk in enumerate(included_chunks)
    )

    return f"""Answer the question based ONLY on the provided context.
If the context doesn't contain enough information, say "I don't have enough information to answer this."

Context:
{context_section}

Question: {question}

Answer:"""


# ---------------------------------------------------------------------------
# Example usage
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 70)
    print("Chapter 1: Prompt Patterns Demo")
    print("=" * 70)

    # --- Zero-shot ---
    print("\n--- Zero-Shot Prompt ---")
    prompt = zero_shot_prompt(
        task="Classify the sentiment of this review as positive, negative, or neutral.",
        context="Review: 'The food was okay but the service was incredibly slow.'",
    )
    print(prompt)

    # --- Few-shot ---
    print("\n--- Few-Shot Prompt ---")
    examples = [
        Example(input="The movie was fantastic!", output="positive"),
        Example(input="Terrible experience, would not recommend.", output="negative"),
        Example(input="It was fine, nothing special.", output="neutral"),
    ]
    prompt = few_shot_prompt(
        task_description="Classify the sentiment of each review as positive, negative, or neutral.",
        examples=examples,
        query="The hotel room was clean but the neighborhood felt unsafe.",
    )
    print(prompt)

    # --- Chain-of-Thought ---
    print("\n--- Chain-of-Thought Prompt ---")
    prompt = chain_of_thought_prompt(
        question="A company has 120 employees. If 15% work remotely and "
        "30% of remote workers use a VPN, how many remote workers use a VPN?"
    )
    print(prompt)

    # --- Structured Output ---
    print("\n--- Structured Output Prompt ---")
    schema = {
        "name": "string",
        "sentiment": "positive | negative | neutral",
        "confidence": "float between 0 and 1",
        "key_phrases": ["list of strings"],
    }
    prompt = structured_output_prompt(
        task="Analyze the sentiment of this product review.",
        output_schema=schema,
        input_data="I absolutely love this laptop! The battery life is amazing "
        "and the keyboard feels great. Only complaint is the webcam quality.",
    )
    print(prompt)

    # --- Context-based prompt (RAG preview) ---
    print("\n--- Context-Based Prompt (RAG Preview) ---")
    prompt = build_context_prompt(
        question="What is transfer learning?",
        context_chunks=[
            "Transfer learning is a machine learning technique where a model "
            "trained on one task is reused as the starting point for a model "
            "on a second task.",
            "Foundation models like BERT and GPT are pre-trained on large "
            "datasets and then fine-tuned for specific downstream tasks. "
            "This is a form of transfer learning.",
        ],
    )
    print(prompt)
