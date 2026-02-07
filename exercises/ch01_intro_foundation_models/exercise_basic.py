"""
=============================================================================
EXERCISE: Foundation Models - Basic
CHAPTER: 1 - Introduction to Building AI Applications with Foundation Models
COMPLEXITY: Basic
=============================================================================

PROBLEM STATEMENT:
    Build a simple text classifier using a foundation model API.
    You'll construct prompts, call the API, and parse structured responses.

EXPECTED TIME: 30-45 minutes

KEY CONCEPTS PRACTICED:
    1. API call construction
    2. Zero-shot vs few-shot prompting
    3. Parsing model responses
    4. Basic error handling

PREREQUISITES:
    - OPENAI_API_KEY set in .env file
    - Basic Python knowledge
    - Understanding of HTTP APIs (helpful but not required)
=============================================================================
"""

from __future__ import annotations

# TODO: Import the necessary modules from the chapter implementation
# Hint: You need FoundationModelClient, Provider, and prompt_patterns
# from chapters.01_intro_foundation_models.foundation_model_client import ...
# from chapters.01_intro_foundation_models.prompt_patterns import ...


# ---------------------------------------------------------------------------
# Exercise 1: Build a Sentiment Classifier
# ---------------------------------------------------------------------------

def classify_sentiment(text: str) -> dict[str, str | float]:
    """Classify the sentiment of a given text using a foundation model.

    Your task:
    1. Create a FoundationModelClient
    2. Construct a prompt that asks the model to classify sentiment
    3. Request the response as JSON with keys: sentiment, confidence, reasoning
    4. Parse the JSON response and return it as a dict

    Args:
        text: The text to classify.

    Returns:
        A dict with keys:
            - "sentiment": one of "positive", "negative", "neutral"
            - "confidence": float between 0 and 1
            - "reasoning": brief explanation of why

    Example:
        >>> result = classify_sentiment("I love this product!")
        >>> result["sentiment"]
        'positive'
        >>> 0.0 <= result["confidence"] <= 1.0
        True
    """
    # TODO: Implement this function
    # Hint 1: Use structured_output_prompt() to build the prompt
    # Hint 2: Use json.loads() to parse the response
    # Hint 3: Strip markdown code fences (```json ... ```) if present
    raise NotImplementedError("Implement classify_sentiment()")


# ---------------------------------------------------------------------------
# Exercise 2: Build a Text Summarizer
# ---------------------------------------------------------------------------

def summarize_text(text: str, max_sentences: int = 3) -> str:
    """Summarize a text into a specified number of sentences.

    Your task:
    1. Create a FoundationModelClient with appropriate parameters
    2. Design a system prompt that makes the model a good summarizer
    3. Construct the user prompt with the text and constraints
    4. Return just the summary text

    Args:
        text: The text to summarize.
        max_sentences: Maximum number of sentences in the summary.

    Returns:
        A summary string with at most max_sentences sentences.

    Example:
        >>> long_text = "..." # A long article
        >>> summary = summarize_text(long_text, max_sentences=2)
        >>> len(summary.split('.')) <= 3  # rough sentence count
        True
    """
    # TODO: Implement this function
    # Hint 1: Use a system prompt like "You are a concise summarizer..."
    # Hint 2: Set temperature low (0.3) for more deterministic output
    # Hint 3: Be specific about the number of sentences in your prompt
    raise NotImplementedError("Implement summarize_text()")


# ---------------------------------------------------------------------------
# Exercise 3: Implement a Simple Conversation Loop
# ---------------------------------------------------------------------------

def run_conversation(topic: str, num_turns: int = 3) -> list[dict[str, str]]:
    """Run a multi-turn conversation about a topic.

    Your task:
    1. Create a ConversationHistory with a relevant system prompt
    2. Generate follow-up questions automatically (model asks itself!)
    3. Track the conversation for the specified number of turns
    4. Return the full conversation as a list of dicts

    This exercise teaches you about:
    - Conversation state management
    - How context accumulates across turns
    - Token usage growth in multi-turn conversations

    Args:
        topic: The topic to discuss.
        num_turns: Number of user-assistant exchange turns.

    Returns:
        A list of dicts, each with "role" and "content" keys.

    Example:
        >>> convo = run_conversation("machine learning", num_turns=2)
        >>> len(convo)  # 2 user + 2 assistant messages
        4
        >>> convo[0]["role"]
        'user'
    """
    # TODO: Implement this function
    # Hint 1: Use ConversationHistory from foundation_model_client
    # Hint 2: For the first turn, ask "Explain {topic} in simple terms"
    # Hint 3: For subsequent turns, use the model to generate a follow-up
    #         question based on the previous answer
    # Hint 4: Print token counts at each turn to see growth
    raise NotImplementedError("Implement run_conversation()")


# ---------------------------------------------------------------------------
# Exercise 4: Token Counting and Cost Estimation
# ---------------------------------------------------------------------------

def estimate_conversation_cost(
    messages: list[str],
    model: str = "gpt-4o-mini",
) -> dict[str, float | int]:
    """Estimate the total token count and cost for a conversation.

    Your task:
    1. Count tokens for each message using count_tokens_openai()
    2. Account for token growth (each turn includes all previous messages)
    3. Estimate total input and output tokens
    4. Calculate estimated cost

    This is important because in multi-turn conversations, costs grow
    QUADRATICALLY (each turn re-sends all previous messages).

    Args:
        messages: List of message strings (alternating user/assistant).
        model: The model to estimate for.

    Returns:
        A dict with:
            - "total_input_tokens": sum of all input tokens across all turns
            - "total_output_tokens": estimated output tokens
            - "estimated_cost_usd": total estimated cost
            - "messages_count": number of messages

    Example:
        >>> msgs = ["Hello", "Hi there!", "Tell me about AI", "AI is..."]
        >>> cost = estimate_conversation_cost(msgs)
        >>> cost["messages_count"]
        4
    """
    # TODO: Implement this function
    # Hint 1: Use count_tokens_openai() from foundation_model_client
    # Hint 2: For turn N, input tokens = sum of tokens for messages 0..N-1
    #         (because the API re-sends the full history)
    # Hint 3: Output tokens ≈ token count of each assistant message
    # Hint 4: Use ModelResponse.estimated_cost_usd pricing as reference
    raise NotImplementedError("Implement estimate_conversation_cost()")


# ---------------------------------------------------------------------------
# Test your implementations
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 70)
    print("Chapter 1 Exercises - Basic")
    print("=" * 70)
    print("\nRun each exercise one at a time by uncommenting below.")
    print("Make sure your .env file has the required API keys.\n")

    # Exercise 1: Sentiment Classifier
    # print("--- Exercise 1: Sentiment Classifier ---")
    # test_texts = [
    #     "This is the best phone I've ever owned!",
    #     "The delivery was late and the product was damaged.",
    #     "It works as expected, nothing more nothing less.",
    # ]
    # for text in test_texts:
    #     result = classify_sentiment(text)
    #     print(f"  Text: {text[:50]}...")
    #     print(f"  Result: {result}\n")

    # Exercise 2: Text Summarizer
    # print("--- Exercise 2: Text Summarizer ---")
    # long_text = (
    #     "Artificial intelligence has transformed many industries over the past decade. "
    #     "Machine learning, a subset of AI, enables systems to learn from data without "
    #     "being explicitly programmed. Deep learning, which uses neural networks with "
    #     "many layers, has been particularly successful in areas like computer vision "
    #     "and natural language processing. Foundation models, trained on vast amounts "
    #     "of data, can be adapted to many different tasks through fine-tuning or "
    #     "prompt engineering. These models represent a paradigm shift in how we "
    #     "build AI applications."
    # )
    # summary = summarize_text(long_text, max_sentences=2)
    # print(f"  Summary: {summary}")

    # Exercise 3: Conversation Loop
    # print("--- Exercise 3: Conversation ---")
    # convo = run_conversation("foundation models", num_turns=2)
    # for msg in convo:
    #     print(f"  [{msg['role']}]: {msg['content'][:100]}...")

    # Exercise 4: Cost Estimation
    # print("--- Exercise 4: Cost Estimation ---")
    # messages = [
    #     "What is a foundation model?",
    #     "A foundation model is a large AI model trained on broad data...",
    #     "How do they differ from traditional ML models?",
    #     "Traditional ML models are trained for specific tasks...",
    #     "Can you give me examples?",
    #     "Examples include GPT-4, Claude, Gemini, and Llama...",
    # ]
    # cost = estimate_conversation_cost(messages)
    # print(f"  Total input tokens: {cost['total_input_tokens']}")
    # print(f"  Total output tokens: {cost['total_output_tokens']}")
    # print(f"  Estimated cost: ${cost['estimated_cost_usd']:.6f}")

    print("\nAll exercises ready! Uncomment the ones you want to try.")
