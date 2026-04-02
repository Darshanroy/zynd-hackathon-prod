# JanSahayak Guardrails & Safety

JanSahayak implements a **Four-Layer Safety Architecture** to ensure reliable, high-accuracy citizen advocacy. It uses **Guardrails AI** for automated validation and correction.

## 1. Input Relevance Guard (Pre-Orchestration)
- **Tool**: `IndianCivicRelevance` Validator.
- **Purpose**: Checks if user queries are related to Indian civic matters.
- **Action**: Redirects non-civic questions (e.g., "Write a Python script") to the `conversation_agent` with an "Out-of-Scope" message.
- **Location**: `orchestrator_node` in `graph.py`.

## 2. Parameter Integrity Guard (Pre-Tool)
- **Tool**: `ValidRange` and `RegexMatch` from Guardrails Hub.
- **Purpose**: Validates tool inputs (`age`, `income`, `family_size`) before execution.
- **Action**: Prevents expensive tool calls or database errors by returning a "Validation Error" if inputs are illogical (e.g., negative income).
- **Location**: `src/tools/tools.py`.

## 3. Semantic Grounding Guard (Post-RAG)
- **Tool**: `GroundingValidator`.
- **Purpose**: Anti-hallucination. Ensures agent responses are based ONLY on retrieved documents.
- **Action**: Comapares generated text with `retrieved_docs`. If details are unsupported, it triggers a **self-correction** retry with a "Fix Facts" instruction.
- **Location**: Specialist nodes in `graph.py`.

## 4. Output Language Guard (Final Refiner)
- **Tool**: `LanguageValidator`.
- **Purpose**: Ensures consistency across multi-lingual interactions.
- **Action**: Verifies that the final response matches the user's selected language (e.g., Hindi, English) and maintains the defined "Citizen-Centric" tone.
- **Location**: `refiner_node` in `graph.py`.
