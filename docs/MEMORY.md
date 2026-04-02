# JanSahayak Advanced Memory System

JanSahayak uses a sophisticated memory architecture to provide personalized, context-aware assistance while maintaining high performance.

## 1. Long-Term Memory (mem0 + Supabase)

We use the **mem0** library to extract and store "facts" about the citizen across multiple sessions.

-   **Backend**: Supabase (PostgreSQL with `pgvector`).
-   **Facts**: When a user mentions their occupation, location, or family details, these are stored as discrete memories.
-   **Retrieval**: Before the Orchestrator makes a decision, it searches the long-term memory for relevant past facts using vector similarity.
-   **Benefit**: If a user comes back after a week, JanSahayak will still "remember" their pending applications or previous eligibility checks.

## 2. Short-Term Context (Sliding Summary)

To prevent the LLM context window (and latency) from growing too large, we implement a **Sliding Summary** pattern.

-   **Trigger**: When the conversation history exceeds **6 messages**.
-   **Process**:
    1.  The `summarizer` node takes the oldest messages.
    2.  An LLM condenses these messages into a concise summary.
    3.  The summary is stored in the `AgentState`.
    4.  The orchestrator and specialists use this summary to maintain context without needing the raw message history.
-   **Location**: `summarize_messages` node in `src/graph.py`.

## 3. Configuration

To enable Supabase storage, ensure the following is in your `.env`:

```env
SUPABASE_POSTGRES_URL=postgresql://postgres.[PROJ_ID]:[PASS]@[HOST]:[PORT]/postgres
```

If the URL is missing, the system automatically falls back to **Local Disk Memory**, ensuring zero-downtime during development.
