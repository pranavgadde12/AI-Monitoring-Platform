# AI Ops Copilot — AI Monitoring Platform

An AI-powered observability platform for real-time log analysis, anomaly detection, and intelligent root cause analysis. Built to help engineering teams diagnose system issues faster using LLM-based insights.

---

## What it does

- **Real-time log ingestion** — Processes high-volume system telemetry from distributed services
- **Anomaly detection** — Automatically flags abnormal patterns in system behavior
- **LLM-powered root cause analysis** — Uses large language models to explain issues in plain English and suggest fixes
- **Interactive dashboards** — Chat interface + visual monitoring panels for live system health
- **Microservices architecture** — Scalable backend built for production workloads

---

## Tech Stack

| Layer | Technologies |
|---|---|
| Frontend | React, interactive dashboards, chat UI |
| Backend | Node.js, Express.js, REST APIs, Microservices |
| AI / LLM | LLM APIs, Prompt Engineering, RAG pipeline |
| DevOps | Docker, Azure |
| Data | Log ingestion pipeline, context retrieval, telemetry processing |

---

## Architecture Overview

```
Log Sources → Ingestion Pipeline → Anomaly Detection Engine
                                          ↓
                              LLM Context Retrieval (RAG)
                                          ↓
                              Root Cause Analysis Response
                                          ↓
                         React Dashboard + Chat Interface
```

---

## Getting Started

```bash
# Clone the repo
git clone https://github.com/pranavgadde12/AI-Monitoring-Platform.git
cd AI-Monitoring-Platform

# Install dependencies
npm install

# Start with Docker
docker-compose up

# Or run locally
npm run dev
```

---

## Key Features

- End-to-end AI pipeline: log ingestion → context retrieval → LLM analysis
- Natural language debugging: ask questions about your system in plain English
- Scalable microservices backend handling high-volume telemetry
- Containerized and cloud-ready (Azure)

---

## Author

**Pranav Gadde** — AI Full-Stack Engineer  
[LinkedIn](https://www.linkedin.com/in/pranav-gadde12) · [Email](mailto:pranavchowdarygadde@gmail.com)
