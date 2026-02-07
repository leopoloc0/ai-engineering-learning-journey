"""
=============================================================================
EXERCISE: Foundation Models - Advanced
CHAPTER: 1 - Introduction to Building AI Applications with Foundation Models
COMPLEXITY: Advanced
=============================================================================

PROBLEM STATEMENT:
    Build a production-quality foundation model gateway with routing,
    fallback, and basic observability. This simulates what companies
    like Anthropic, OpenAI, and startups build internally.

EXPECTED TIME: 60-90 minutes

KEY CONCEPTS PRACTICED:
    1. Model routing and fallback strategies
    2. Observability and metrics collection
    3. Cost optimization under constraints
    4. Building abstractions that scale

PREREQUISITES:
    - Completed exercise_basic.py and exercise_intermediate.py
    - Understanding of design patterns (Strategy, Observer)
    - Familiarity with dataclasses and typing
=============================================================================
"""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


# ---------------------------------------------------------------------------
# Exercise 1: Model Router
# ---------------------------------------------------------------------------

@dataclass
class RoutingConfig:
    """Configuration for routing requests to different models."""
    fast_model: str = "gpt-4o-mini"
    quality_model: str = "gpt-4o"
    cost_threshold_usd: float = 0.01  # Route to fast model if estimated cost > this
    latency_threshold_ms: float = 2000  # Route to fast model if expected latency > this
    complexity_keywords: list[str] = field(default_factory=lambda: [
        "analyze", "compare", "explain in detail", "step by step",
        "comprehensive", "all aspects",
    ])


class ModelRouter:
    """Routes requests to appropriate models based on task complexity.

    In production, model routing is a key cost optimization strategy.
    Not every request needs GPT-4. Simple queries can use cheaper, faster
    models while complex ones get the premium model.

    Real-world routing strategies:
    1. Keyword-based (this exercise): Simple but effective for many cases
    2. Classifier-based: Train a small model to predict complexity
    3. Cascade: Try cheap model first, escalate if confidence is low
    4. User-tier based: Premium users get better models

    Your task:
    - Implement route() to select the appropriate model
    - Consider prompt length, keywords, and config thresholds
    - Return the model name and reasoning for the choice
    """

    def __init__(self, config: RoutingConfig | None = None) -> None:
        self.config = config or RoutingConfig()

    def route(self, prompt: str, system_prompt: str = "") -> tuple[str, str]:
        """Determine which model to use for a given request.

        Args:
            prompt: The user's prompt.
            system_prompt: The system prompt.

        Returns:
            Tuple of (model_name, reasoning) explaining the routing decision.

        Example:
            >>> router = ModelRouter()
            >>> model, reason = router.route("What is 2+2?")
            >>> model
            'gpt-4o-mini'
            >>> "simple" in reason.lower()
            True
        """
        # TODO: Implement routing logic
        # Hint 1: Check for complexity_keywords in the prompt
        # Hint 2: Consider total prompt length (longer = probably more complex)
        # Hint 3: Return (model_name, reasoning_string)
        raise NotImplementedError("Implement ModelRouter.route()")


# ---------------------------------------------------------------------------
# Exercise 2: Fallback Chain
# ---------------------------------------------------------------------------

class FallbackChain:
    """Implements a fallback strategy across multiple providers.

    If one provider fails (rate limit, outage, error), automatically
    try the next one. This is essential for production reliability.

    Real-world example: If OpenAI is down, fall back to Anthropic.
    If Anthropic is slow, fall back to a local model.

    Your task:
    - Implement call() to try providers in order
    - Track failures and latency per provider
    - Implement circuit breaker pattern: if a provider fails N times
      in a row, skip it for M seconds before trying again

    Circuit breaker states:
    - CLOSED: Normal operation, requests go through
    - OPEN: Provider is failing, skip it
    - HALF_OPEN: Try one request to see if provider recovered
    """

    def __init__(
        self,
        providers: list[dict[str, Any]],
        max_failures: int = 3,
        cooldown_seconds: float = 60,
    ) -> None:
        """
        Args:
            providers: List of dicts with keys:
                - "provider": Provider enum value
                - "model": model name string
                - "priority": int (lower = higher priority)
            max_failures: Consecutive failures before opening circuit
            cooldown_seconds: How long to wait before retrying a failed provider
        """
        self.providers = sorted(providers, key=lambda p: p["priority"])
        self.max_failures = max_failures
        self.cooldown_seconds = cooldown_seconds

        # TODO: Initialize tracking state
        # Hint: Track failure_count and last_failure_time per provider
        raise NotImplementedError("Implement FallbackChain.__init__()")

    def call(self, prompt: str, system_prompt: str = "") -> Any:
        """Try providers in priority order with circuit breaking.

        Returns:
            ModelResponse from the first successful provider.

        Raises:
            RuntimeError: If all providers fail.
        """
        # TODO: Implement fallback logic
        # Hint 1: For each provider, check if circuit is open
        # Hint 2: If closed or half-open, try the call
        # Hint 3: On success, reset failure count
        # Hint 4: On failure, increment failure count
        # Hint 5: If all providers fail, raise RuntimeError
        raise NotImplementedError("Implement FallbackChain.call()")


# ---------------------------------------------------------------------------
# Exercise 3: Request Logger / Observability
# ---------------------------------------------------------------------------

@dataclass
class RequestLog:
    """A single logged API request."""
    timestamp: float
    provider: str
    model: str
    prompt_preview: str  # First 100 chars of prompt
    input_tokens: int
    output_tokens: int
    latency_ms: float
    estimated_cost_usd: float
    success: bool
    error: str = ""


class ObservabilityCollector:
    """Collects metrics from API calls for monitoring and debugging.

    In production AI systems, observability is critical:
    - Track cost per user/feature/endpoint
    - Monitor latency percentiles (p50, p95, p99)
    - Detect model degradation (quality drops)
    - Alert on error rate spikes

    Your task:
    - Implement log_request() to record requests
    - Implement get_summary() to compute aggregate metrics
    - Implement get_cost_by_model() for cost breakdown
    - Implement detect_anomalies() for basic anomaly detection
    """

    def __init__(self) -> None:
        self.logs: list[RequestLog] = []

    def log_request(self, log: RequestLog) -> None:
        """Record a request log."""
        # TODO: Implement (simple - just append)
        raise NotImplementedError("Implement log_request()")

    def get_summary(self) -> dict[str, Any]:
        """Get aggregate metrics across all logged requests.

        Returns:
            Dict with keys:
                - total_requests: int
                - success_rate: float
                - total_cost_usd: float
                - avg_latency_ms: float
                - p95_latency_ms: float
                - total_input_tokens: int
                - total_output_tokens: int
                - requests_by_provider: dict[str, int]
        """
        # TODO: Implement
        # Hint: For p95 latency, sort latencies and pick the 95th percentile
        raise NotImplementedError("Implement get_summary()")

    def get_cost_by_model(self) -> dict[str, float]:
        """Get total cost breakdown by model.

        Returns:
            Dict mapping model name to total cost in USD.
        """
        # TODO: Implement
        raise NotImplementedError("Implement get_cost_by_model()")

    def detect_anomalies(
        self,
        latency_threshold_multiplier: float = 3.0,
        error_rate_threshold: float = 0.2,
        window_size: int = 10,
    ) -> list[str]:
        """Detect anomalies in recent requests.

        Check for:
        1. Latency spike: recent avg latency > historical avg * multiplier
        2. Error rate spike: recent error rate > threshold
        3. Cost spike: recent cost > 2x historical average cost

        Args:
            latency_threshold_multiplier: Flag if recent latency exceeds
                historical avg by this factor.
            error_rate_threshold: Flag if recent error rate exceeds this.
            window_size: Number of recent requests to consider.

        Returns:
            List of anomaly description strings.
        """
        # TODO: Implement
        # Hint 1: Split logs into "recent" (last window_size) and "historical"
        # Hint 2: Compare averages between the two groups
        # Hint 3: Return descriptive messages for any anomalies found
        raise NotImplementedError("Implement detect_anomalies()")


# ---------------------------------------------------------------------------
# Exercise 4: Build a Mini Model Gateway (Integration)
# ---------------------------------------------------------------------------

class ModelGateway:
    """A production-style model gateway combining routing, fallback, and observability.

    This is the integration exercise: combine everything from exercises 1-3
    into a single, cohesive system.

    Architecture:
        User Request
            → ModelRouter (selects model tier)
            → FallbackChain (handles failures)
            → ObservabilityCollector (logs metrics)
            → Response

    Your task:
    - Wire together the Router, FallbackChain, and Collector
    - Implement process_request() as the main entry point
    - Ensure all requests are logged regardless of success/failure
    - Add a get_dashboard() method that returns system health metrics
    """

    def __init__(self) -> None:
        # TODO: Initialize router, fallback chain, and collector
        raise NotImplementedError("Implement ModelGateway.__init__()")

    def process_request(
        self,
        prompt: str,
        system_prompt: str = "",
    ) -> Any:
        """Process a request through the full gateway pipeline.

        Steps:
        1. Route to determine which model tier to use
        2. Call through fallback chain for reliability
        3. Log the request and response
        4. Return the response

        Returns:
            ModelResponse from the selected model.
        """
        # TODO: Implement
        raise NotImplementedError("Implement process_request()")

    def get_dashboard(self) -> dict[str, Any]:
        """Return a dashboard view of system health.

        Returns:
            Dict with keys from ObservabilityCollector.get_summary()
            plus routing stats and anomaly alerts.
        """
        # TODO: Implement
        raise NotImplementedError("Implement get_dashboard()")


# ---------------------------------------------------------------------------
# Test your implementations
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 70)
    print("Chapter 1 Exercises - Advanced")
    print("=" * 70)
    print("\nThese exercises build on each other.")
    print("Complete them in order: Router → Fallback → Observability → Gateway")
    print("\nUncomment sections below as you complete each exercise.\n")

    # Exercise 1: Model Router
    # print("--- Exercise 1: Model Router ---")
    # router = ModelRouter()
    # test_prompts = [
    #     "What is 2+2?",
    #     "Analyze the pros and cons of microservices vs monolith architecture in detail.",
    #     "Translate 'hello' to Spanish.",
    #     "Compare and contrast all aspects of Python vs Rust for systems programming.",
    # ]
    # for prompt in test_prompts:
    #     model, reason = router.route(prompt)
    #     print(f"  Prompt: {prompt[:60]}...")
    #     print(f"  → Model: {model} | Reason: {reason}\n")

    # Exercise 2: Fallback Chain
    # print("--- Exercise 2: Fallback Chain ---")
    # (Requires API keys)

    # Exercise 3: Observability
    # print("--- Exercise 3: Observability ---")
    # collector = ObservabilityCollector()
    # # ... add sample logs and test metrics

    # Exercise 4: Model Gateway
    # print("--- Exercise 4: Model Gateway ---")
    # gateway = ModelGateway()
    # response = gateway.process_request("What is machine learning?")
    # print(gateway.get_dashboard())

    print("\nAll exercises ready! Work through them in order.")
