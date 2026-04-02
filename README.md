# JanSahayak: Pro-Citizen Multi-Agent System

JanSahayak is a production-grade multi-agent system (MAS) designed to help Indian citizens navigate government policies, schemes, and benefits. It uses **LangGraph** for sophisticated orchestration and **Guardrails AI** for industry-standard safety.

**🌟 Live Demo:** [https://huggingface.co/spaces/Darshankumarr03/JanSahayak](https://huggingface.co/spaces/Darshankumarr03/JanSahayak)

## 🎯 Key Features

- **🛡️ 4-Layer Guardrails**: Powered by **Guardrails AI** to ensure relevance, parameter integrity, grounding (anti-hallucination), and language consistency.
- **🔍 Agentic RAG**: Multi-step retrieval and analysis using specialized agents for Policy, Eligibility, and Benefits.
- **📡 Real-time Observability**: Integrated with **Arize Phoenix** for local OpenTelemetry tracing of all agent coordination and tool calls.
- **🇮🇳 Multi-lingual Support**: Built-in support for multiple Indian languages with automated output refinement.
- **🔒 Secure Identity**: Uses **Zynd x402** protocols for authorized access to policy and government data.

## 🏗️ System Architecture

```mermaid
graph TD
    User([User Query]) --> Guard[Input Relevance Guard]
    Guard --> Orchestrator{Orchestrator}
    
    Orchestrator --> Policy[Policy Navigator]
    Orchestrator --> Eligibility[Eligibility Agent]
    Orchestrator --> Benefits[Benefits Agent]
    Orchestrator --> Advocacy[Advocacy Agent]
    
    subgraph Specialists
        Policy
        Eligibility
        Benefits
        Advocacy
    end
    
    Specialists --> RAG[Agentic RAG]
    Specialists --> GroundGuard[Grounding Guard]
    
    GroundGuard --> Refiner[Final Refiner]
    Refiner --> Output([User Response])
```

## 🚀 Quick Start

### 1. Prerequisites
- **Python 3.10+**
- **Ollama** (running `smollm2:1.7b` or `gemini-pro`)
- **Arize Phoenix** (installed via dependencies)

### 2. Installation
```bash
git clone https://github.com/Darshanroy/zynd-hackathon-prod.git
cd zynd-hackathon-prod
pip install -r requirements.txt
```

### 3. Run the Application
```bash
# Flask Web Interface
python src/app.py

# Telegram Bot
python src/telegram_bot.py

# Access Traces (Arize Phoenix)
# Navigate to http://localhost:6006
```

## 📁 Technical Documentation

For deep dives into the system design, check the `docs/` directory:
- [ARCHITECTURE.md](./docs/ARCHITECTURE.md): MAS workflow and agent hand-offs.
- [GUARDRAILS.md](./docs/GUARDRAILS.md): Details on the 4-layer safety architecture.
- [DEVELOPMENT.md](./docs/DEVELOPMENT.md): Local setup and observability guide.

## 🔧 Technology Stack

- **Orchestration**: LangGraph, LangChain
- **Safety**: Guardrails AI
- **Observability**: Arize Phoenix, OpenTelemetry
- **LLM**: Local (smollm2 via Ollama) or Cloud (Gemini)
- **Vector DB**: ChromaDB / FAISS

---
*Built with ❤️ for Indian Citizens.*
