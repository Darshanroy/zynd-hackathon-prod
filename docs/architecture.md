# JanSahayak MAS Architecture

JanSahayak is a multi-agent system (MAS) designed to assist Indian citizens in navigating government schemes and policies. It uses a modular, stateful architecture built on **LangGraph**.

## 1. Core Workflow

The system follows an orchestration-specialization pattern:

1.  **Orchestrator Node**: Analyzes the user's query and routes it to the appropriate specialist agent (Policy, Eligibility, Benefits, or Advocacy).
2.  **Specialist Nodes**: Each specialist is a dedicated subgraph that performs RAG (Retrieval-Augmented Generation) and tool execution.
3.  **Refiner Node**: Finalizes the agent's response, ensuring it matches the user's selected language and maintains a consistent, empathetic tone.

## 2. Agent Ecosystem

| Agent | Responsibility | Key Tools |
| :--- | :--- | :--- |
| **Orchestrator** | Intent detection and routing | N/A |
| **Policy Navigator** | Deep analysis of scheme documents | `retrieve_policy`, `scrape_policy_updates` |
| **Eligibility Verification** | Checking citizen criteria against rules | `check_eligibility_rules`, `EligibilityEngine` |
| **Benefits Matching** | Identifying specific financial/social benefits | `find_benefits_database` |
| **Citizen Advocate** | Filing assistance and document verification | `verify_citizen_document`, `prefill_application_form` |

## 3. State Management

The system maintains a centralized `AgentState` that tracks:
-   `messages`: Conversation history.
-   `user_profile`: Extracted citizen data (age, income, location).
-   `current_intent`: The active task assigned by the orchestrator.
-   `context`: Retrieved snippets for grounding.
-   `language`: The user's preferred language (English, Hindi, etc.).

## 4. Communication & Coordination

Agents communicate by updating the shared state. Hand-offs are explicit, and the graph structure ensures that control always returns to the orchestrator for the next user turn or to the refiner for final output.
