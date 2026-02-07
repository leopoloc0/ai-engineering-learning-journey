"""
=============================================================================
EXERCISE: Foundation Models - Intermediate
CHAPTER: 1 - Introduction to Building AI Applications with Foundation Models
COMPLEXITY: Intermediate
=============================================================================

PROBLEM STATEMENT:
    Build a mini AI application that compares model providers, implements
    basic output validation, and handles real-world edge cases.

EXPECTED TIME: 45-60 minutes

KEY CONCEPTS PRACTICED:
    1. Provider comparison and selection
    2. Output validation and parsing
    3. Retry logic for unreliable outputs
    4. Temperature and parameter tuning

PREREQUISITES:
    - Completed exercise_basic.py
    - Both OPENAI_API_KEY and ANTHROPIC_API_KEY set in .env
=============================================================================
"""

from __future__ import annotations

import json
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: Model Output Validator
# ---------------------------------------------------------------------------

@dataclass
class ValidationResult:
    """Result of validating a model's output."""
    is_valid: bool
    parsed_data: dict | None
    error_message: str = ""


def validate_json_output(
    raw_output: str,
    required_fields: list[str],
    field_validators: dict[str, callable] | None = None,
) -> ValidationResult:
    """Validate and parse JSON output from a language model.

    Models don't always return perfect JSON. This function handles:
    1. Stripping markdown code fences (```json ... ```)
    2. Handling leading/trailing whitespace
    3. Validating required fields exist
    4. Running custom validators on specific fields

    Your task:
    - Parse the raw output as JSON (handle code fences)
    - Check all required_fields are present
    - Run field_validators if provided
    - Return a ValidationResult

    Args:
        raw_output: Raw string from the model.
        required_fields: Fields that must be present in the JSON.
        field_validators: Optional dict of field_name -> validation function.
            Each function takes the field value and returns bool.

    Example:
        >>> result = validate_json_output(
        ...     '```json\\n{"name": "test", "score": 0.8}\\n```',
        ...     required_fields=["name", "score"],
        ...     field_validators={"score": lambda x: 0 <= x <= 1},
        ... )
        >>> result.is_valid
        True
        >>> result.parsed_data["name"]
        'test'
    """
    # TODO: Implement this function
    # Hint 1: Use .strip() and check for ```json prefix
    # Hint 2: Try json.loads() in a try/except
    # Hint 3: Check each required_field exists in the parsed dict
    # Hint 4: Run validators if provided, catch exceptions
    raise NotImplementedError("Implement validate_json_output()")


# ---------------------------------------------------------------------------
# Exercise 2: Retry with Validation
# ---------------------------------------------------------------------------

def call_with_retry(
    client,  # FoundationModelClient
    prompt: str,
    system_prompt: str,
    required_fields: list[str],
    max_retries: int = 3,
    temperature_decay: float = 0.1,
) -> dict:
    """Call a model and retry if the output doesn't validate.

    In production, models sometimes return malformed output. A robust
    application retries with adjusted parameters.

    Strategy:
    1. Call the model with the given prompt
    2. Validate the JSON output
    3. If invalid, reduce temperature and retry
    4. If all retries fail, raise an exception

    Your task:
    - Implement the retry loop
    - Decrease temperature on each retry (more deterministic = more reliable)
    - Log each attempt for debugging
    - Return the validated, parsed data

    Why decrease temperature?
    Lower temperature = less random = more likely to follow format instructions.
    Starting higher allows creativity; falling back to lower ensures compliance.

    Args:
        client: A FoundationModelClient instance.
        prompt: The prompt to send.
        system_prompt: System prompt to use.
        required_fields: Fields that must be in the JSON response.
        max_retries: Maximum number of attempts.
        temperature_decay: Amount to reduce temperature per retry.

    Returns:
        Parsed dict from the validated JSON response.

    Raises:
        ValueError: If all retries fail.
    """
    # TODO: Implement this function
    # Hint 1: Store original temperature, restore it after
    # Hint 2: Use validate_json_output() from Exercise 1
    # Hint 3: On each retry, decrease client.temperature
    # Hint 4: Print attempt number and validation errors for debugging
    raise NotImplementedError("Implement call_with_retry()")


# ---------------------------------------------------------------------------
# Exercise 3: Provider Benchmark
# ---------------------------------------------------------------------------

@dataclass
class BenchmarkResult:
    """Results from benchmarking a model on a set of tasks."""
    provider: str
    model: str
    avg_latency_ms: float
    avg_input_tokens: int
    avg_output_tokens: int
    total_cost_usd: float
    success_rate: float  # Fraction of valid outputs
    results: list[dict]


def benchmark_providers(
    prompts: list[str],
    system_prompt: str = "",
    required_output_fields: list[str] | None = None,
) -> list[BenchmarkResult]:
    """Benchmark multiple providers on the same set of prompts.

    This is a critical practice in AI engineering: never commit to a
    single provider without benchmarking. Models differ in:
    - Latency (how fast they respond)
    - Quality (how good the outputs are)
    - Cost (price per token)
    - Reliability (how often they return valid outputs)

    Your task:
    1. Run each prompt through OpenAI and Anthropic
    2. Validate outputs if required_output_fields is set
    3. Collect metrics (latency, tokens, cost, success rate)
    4. Return BenchmarkResult for each provider

    Args:
        prompts: List of prompts to test.
        system_prompt: System prompt to use for all calls.
        required_output_fields: If set, validate JSON output has these fields.

    Returns:
        List of BenchmarkResult, one per provider.
    """
    # TODO: Implement this function
    # Hint 1: Use FoundationModelClient with each Provider
    # Hint 2: Track metrics per-call, then aggregate
    # Hint 3: Handle errors gracefully (don't let one failure stop the whole benchmark)
    # Hint 4: Print a comparison table at the end
    raise NotImplementedError("Implement benchmark_providers()")


# ---------------------------------------------------------------------------
# Exercise 4: Prompt Optimizer
# ---------------------------------------------------------------------------

def optimize_prompt_for_cost(
    base_prompt: str,
    test_inputs: list[str],
    target_quality: float = 0.8,
) -> dict[str, str | float]:
    """Find the shortest prompt that maintains quality above a threshold.

    Token cost is dominated by input tokens in applications that make
    many API calls. Shorter prompts = lower cost per call.

    Your task:
    1. Start with the full base_prompt
    2. Try progressively shorter versions (remove examples, simplify instructions)
    3. Measure quality on test_inputs (you define what "quality" means)
    4. Return the shortest prompt that keeps quality >= target_quality

    This exercise teaches you about the prompt length vs quality trade-off,
    which is one of the most important optimizations in production AI apps.

    Args:
        base_prompt: The full, high-quality prompt.
        test_inputs: Inputs to test prompt quality on.
        target_quality: Minimum acceptable quality score (0-1).

    Returns:
        Dict with:
            - "optimized_prompt": The shortest acceptable prompt
            - "original_tokens": Token count of original prompt
            - "optimized_tokens": Token count of optimized prompt
            - "token_reduction_pct": Percentage reduction in tokens
            - "quality_score": Quality on the test set
    """
    # TODO: Implement this function
    # This is intentionally open-ended. Consider these approaches:
    # - Remove examples one by one and measure impact
    # - Simplify wordy instructions
    # - Remove redundant constraints
    # - Use shorter words/phrases
    #
    # For "quality measurement", you could:
    # - Check if output format is correct
    # - Compare to a reference output
    # - Use another model as a judge
    raise NotImplementedError("Implement optimize_prompt_for_cost()")


# ---------------------------------------------------------------------------
# Test your implementations
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 70)
    print("Chapter 1 Exercises - Intermediate")
    print("=" * 70)

    # Exercise 1: JSON Validator
    # print("--- Exercise 1: JSON Validator ---")
    # test_cases = [
    #     ('{"name": "test", "score": 0.8}', ["name", "score"]),
    #     ('```json\n{"name": "test"}\n```', ["name", "score"]),  # missing field
    #     ('not json at all', ["name"]),
    #     ('{"score": 1.5}', ["score"]),  # invalid value
    # ]
    # validators = {"score": lambda x: isinstance(x, (int, float)) and 0 <= x <= 1}
    # for raw, fields in test_cases:
    #     result = validate_json_output(raw, fields, validators)
    #     print(f"  Input: {raw[:40]}...")
    #     print(f"  Valid: {result.is_valid} | Error: {result.error_message}\n")

    # Exercise 2: Retry with Validation
    # print("--- Exercise 2: Retry with Validation ---")
    # (Requires API key - uncomment and run)

    # Exercise 3: Provider Benchmark
    # print("--- Exercise 3: Provider Benchmark ---")
    # (Requires both API keys - uncomment and run)

    # Exercise 4: Prompt Optimizer
    # print("--- Exercise 4: Prompt Optimizer ---")
    # (Requires API key - uncomment and run)

    print("\nAll exercises ready! Uncomment the ones you want to try.")
