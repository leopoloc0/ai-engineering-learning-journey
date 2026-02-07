# AI Engineering Learning Repository - Claude Code Guide

## Repository Purpose
This repository contains implementations, exercises, and learning materials for "AI Engineering" by Chip Huyen. The goal is to deeply internalize concepts through hands-on coding and real-world applications.

## Project Structure
```
ai-engineering/
├── chapters/           # Code organized by book chapters
├── exercises/          # Practice problems and solutions
├── projects/          # End-to-end projects applying concepts
├── notes/             # Learning notes and summaries
├── experiments/       # Experimental implementations
└── utils/             # Shared utilities and helpers
```

## Learning Approach

### For Each Chapter/Concept:
1. **Implementation First**: Write working code before optimization
2. **Progressive Complexity**: Start simple, add sophistication incrementally
3. **Production-Ready**: Write code as if it's going to production (proper error handling, logging, tests)
4. **Documentation**: Explain WHY, not just WHAT

## Guidelines for Claude Code

### Code Style & Quality
- Use Python 3.10+ features where appropriate
- Follow PEP 8, but prioritize readability
- Add type hints for all functions
- Include docstrings with examples
- Write tests alongside implementation (pytest)
- Add inline comments for complex logic or trade-offs

### Implementation Standards
```python
# Example structure for implementations
"""
Module: [concept_name]
Chapter: [X]
Topic: [specific topic]

Description:
    Brief description of what this implements and why.

Key Concepts:
    - Concept 1: explanation
    - Concept 2: explanation

Production Considerations:
    - What would need to change for production use
    - Scalability concerns
    - Monitoring points
"""
```

### When Helping Me Learn

#### 1. Code Implementation
- Start with a clear problem statement
- Show multiple approaches when relevant (e.g., "naive approach" vs "optimized approach")
- Explain trade-offs explicitly (latency vs accuracy, simplicity vs performance)
- Add TODO comments for extensions or improvements I should try

#### 2. Create Practical Exercises
After implementing a concept, create:
- `exercises/chapterX_concept_basic.py` - Fundamental understanding
- `exercises/chapterX_concept_intermediate.py` - Apply to new scenario
- `exercises/chapterX_concept_advanced.py` - Integration with other concepts

Include:
- Clear problem description
- Expected inputs/outputs
- Test cases
- Hints (in comments)
- Solution skeleton (leave key parts for me to implement)

#### 3. Real-World Context
In code comments or accompanying markdown, explain:
- How companies like Anthropic, OpenAI, Google use this in production
- What the book doesn't cover that matters in practice
- Common pitfalls and debugging strategies
- Links to relevant papers, blog posts, or documentation

#### 4. Testing & Validation
For each implementation:
- Unit tests for core functionality
- Integration tests where appropriate
- Performance benchmarks for algorithms
- Example usage in `if __name__ == "__main__"` block

### Project Types

#### Type 1: Concept Implementation
Pure implementation of concepts from the book.
```
chapters/03_data_engineering/
├── data_pipeline.py          # Main implementation
├── test_data_pipeline.py     # Tests
├── README.md                 # Concept explanation + design decisions
└── example_usage.ipynb       # Jupyter notebook with examples
```

#### Type 2: Exercises
Practice problems to solidify understanding.
```
exercises/05_feature_engineering/
├── problem_statement.md
├── starter_code.py
├── solution.py
├── test_solution.py
└── explanation.md           # Why this solution works
```

#### Type 3: End-to-End Projects
Applying multiple concepts together.
```
projects/recommendation_system/
├── src/
│   ├── data/
│   ├── models/
│   ├── training/
│   └── serving/
├── tests/
├── notebooks/
├── README.md                # Architecture decisions
└── LEARNINGS.md            # What I learned building this
```

### Documentation Format

#### For Each Implementation File
Include at the top:
```python
"""
=============================================================================
CONCEPT: [Name]
CHAPTER: [X] - [Chapter Title]
COMPLEXITY: [Basic/Intermediate/Advanced]
=============================================================================

WHAT THIS IMPLEMENTS:
    Brief description

KEY LEARNING OBJECTIVES:
    1. Objective one
    2. Objective two

PRODUCTION GAPS:
    - What's missing for production use
    - What would need to be added

RELATED CONCEPTS:
    - Link to other chapters/concepts
    - Dependencies

FURTHER READING:
    - Papers, blogs, docs
=============================================================================
"""
```

#### For Each README.md
Use this structure:
```markdown
# [Concept Name]

## Overview
Brief explanation in simple terms

## Key Concepts
- Concept with explanation
- Why it matters

## Implementation Details
Design decisions and trade-offs

## Usage Examples
Practical examples with expected outputs

## Exercises
Links to related exercises

## Production Considerations
What's needed for real-world use

## Resources
Papers, blog posts, documentation
```

### When I Ask for Help

#### "Implement [concept]"
1. Ask clarifying questions about scope and complexity level
2. Create file structure
3. Implement with progressive complexity
4. Add comprehensive tests
5. Create a companion README
6. Suggest follow-up exercises

#### "Explain [concept]"
1. Provide simple analogy
2. Technical explanation with diagrams (ASCII art or mermaid)
3. Show code example
4. Explain trade-offs and alternatives
5. Link to relevant implementations in the repo

#### "Create exercises for [topic]"
1. Generate 3 exercises (basic, intermediate, advanced)
2. Provide problem statements with test cases
3. Create starter code with TODOs
4. Add solutions in separate files
5. Include explanation of why solutions work

#### "Debug this"
1. Identify the issue
2. Explain why it's happening
3. Show the fix
4. Explain how to prevent similar issues
5. Add a test case that would have caught it

#### "Review my code"
1. Check correctness
2. Suggest improvements for:
   - Performance
   - Readability
   - Production-readiness
   - Test coverage
3. Explain trade-offs of different approaches
4. Point out edge cases I might have missed

### Testing Philosophy
- Every implementation should have tests
- Tests should be educational (clear what they're validating)
- Include both happy path and edge cases
- Performance tests for algorithms
- Use pytest with clear test names: `test_feature_name_expected_behavior()`

### Dependencies Management
- Use `pyproject.toml` for dependency management
- Pin versions for reproducibility
- Separate dev dependencies
- Document why each major dependency is needed

### Jupyter Notebooks
Use notebooks for:
- Exploratory analysis
- Visualizations
- Step-by-step walkthroughs
- Experimental code

Keep notebooks clean:
- Clear markdown explanations
- One concept per notebook
- Reproducible (set random seeds)
- Link to production code implementations

### Progress Tracking
Help me maintain a `PROGRESS.md` file:
- Chapters completed
- Concepts mastered
- Exercises solved
- Projects built
- Areas needing review

### Learning Notes
For each major concept, help me create notes in `notes/`:
- Mental models and analogies
- Key takeaways (3-5 bullet points)
- Code snippets worth memorizing
- Common pitfalls
- Real-world applications
- Questions for spaced repetition (1 week, 1 month)

## My Learning Context

**Background:**
- [Your programming experience]
- [Your ML/AI experience]
- [Your goals with this book]

**Learning Style:**
- [How you learn best]
- [Preferred complexity level]

**Goals:**
- [What you want to achieve]
- [Timeline if any]

## Commands & Workflows

### Starting a New Chapter
"I'm starting Chapter [X] on [topic]. Help me set up the structure and implement the first concept: [concept name]"

### Working on Exercises
"Create exercises for [concept] at [basic/intermediate/advanced] level"

### Building a Project
"Let's build an end-to-end project that demonstrates [concepts]. I want to focus on [specific aspects]"

### Review Session
"Review my implementation of [concept] and suggest improvements for production-readiness"

### Debugging
"I'm getting [error/unexpected behavior] in [file]. Help me debug and understand why this is happening"

## Success Metrics
- Can explain concepts clearly to others
- Can implement from scratch without reference
- Can identify when to use which approach
- Can debug issues independently
- Can make production-ready design decisions

## Repository Goals
1. ✅ Comprehensive implementations of all major concepts
2. ✅ Extensive exercise library
3. ✅ 3+ end-to-end projects
4. ✅ Well-documented code and decisions
5. ✅ Ready to serve as portfolio/learning resource for others

---

**Note to Claude Code**: This repository is a learning journey. Prioritize clarity and educational value over brevity. When in doubt, over-explain rather than under-explain. Help me build both understanding AND practical skills.
