# VAHI OS
### AI Chief of Staff for Students

> A production-ready AI Operating System that helps students learn, research, code, organize, and accomplish academic work using **Google Agent Development Kit (ADK)**, **Model Context Protocol (MCP)**, persistent memory, and collaborative multi-agent AI.

![VAHI Banner](docs/images/logo.png)

---

##  Overview

Students constantly switch between chatbots, browsers, IDEs, calendars, notes, and productivity tools. These systems solve isolated problems but fail to understand the student's long-term goals or collaborate effectively.

**VAHI OS** addresses this challenge by acting as an **AI Chief of Staff**—a persistent, explainable, and secure AI Operating System that coordinates specialized agents to help students throughout their academic journey.

Unlike traditional AI assistants, VAHI OS:

-  Remembers previous interactions
-  Coordinates multiple specialized AI agents
-  Uses Model Context Protocol (MCP) for external tool integration
-  Uses Google ADK for intelligent orchestration
-  Explains every decision through observability
-  Prioritizes security and evaluation
-  Stores reusable AI-generated artifacts

---

# ✨ Features

## 🤖 Multi-Agent Architecture

- Root Orchestrator
- Planner Agent
- Memory Agent
- Research Agent
- Coding Agent
- Assignment Agent
- Security Agent
- Evaluation Agent

---

## 🧠 Persistent Memory

- Long-term memory
- Conversation history
- Personalized context
- Digital Twin
- Preference learning

---

## 🔌 MCP Integration

Supports secure external tool access through MCP.

Current integrations include:

- Filesystem MCP
- GitHub MCP
- Search MCP
- Local Knowledge MCP

---

## 📊 Explainability & Observatory

Every execution is fully traceable.

Users can inspect:

- Agent execution timeline
- Tool invocations
- Memory retrieval
- Evaluation metrics
- Security events

---

## 📂 Artifact Workspace

Generate and manage:

- Study plans
- Research reports
- Notes
- Code
- Documentation

Artifacts can be previewed, downloaded, and reused.

---

## 🔒 Security

Built-in protection against:

- Prompt Injection
- Unauthorized tool execution
- Unsafe actions
- Permission violations

Security events are recorded and displayed in the dashboard.

---

## 📈 Evaluation

Every response is evaluated using backend-generated metrics:

- Response Quality
- Confidence
- Latency
- Hallucination Risk
- Tool Usage
- Memory Usage

---

# 🏗️ Architecture

```
                User
                  │
        Voice / Chat Interface
                  │
        Google ADK Root Agent
                  │
     ┌────────────┴────────────┐
     │                         │
 Planner Agent          Memory Agent
     │                         │
     └────────────┬────────────┘
                  │
        Specialized Agents
                  │
 ┌────────────────┼────────────────┐
 │                │                │
Research      Coding         Assignment
                  │
             MCP Gateway
                  │
 Filesystem • GitHub • Search • Knowledge
                  │
        Evaluation & Security
                  │
      Observatory & Artifacts
```

---

# 🛠️ Technology Stack

### Frontend

- React
- Vite
- Tailwind CSS
- Zustand

### Backend

- FastAPI
- Python

### AI

- Google Gemini
- Google Agent Development Kit (ADK)

### Agent Communication

- Model Context Protocol (MCP)

### Infrastructure

- Docker
- Docker Compose
- Google Cloud Run

---

# 📁 Repository Structure

```
backend/
frontend/
docs/
deployment/
assets/
scripts/
README.md
```

---

# 🚀 Getting Started

## Prerequisites

- Python 3.11+
- Node.js 22+

# 📚 Documentation

Project documentation is organized under:

```
docs/

architecture/

deployment/

security/

evaluation/

agents/

implementation/

planning/
```

# 🏆 Competition

This project was developed for the **Google × Kaggle Vibecoding Agents Capstone**.

Submission Track:

**Concierge Agents**

---

# 📄 License

MIT License

---

# ⭐ Acknowledgements

- Google Agent Development Kit (ADK)
- Google Gemini
- Model Context Protocol (MCP)
- FastAPI
- React
- Docker
- Kaggle