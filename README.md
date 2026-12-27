# CodeTrace

### AI-Powered Code Change Impact Analysis & Regression Test Recommendation Platform

**Change with confidence. Ship without surprises.**

![Python](https://img.shields.io/badge/Python-3.13-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![React](https://img.shields.io/badge/React-Frontend-61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-Supported-blue)
![Docker](https://img.shields.io/badge/Docker-Containerized-blue)
![Tests](https://img.shields.io/badge/CI%20Suite-94%20Tests-brightgreen)
![AI](https://img.shields.io/badge/AI-Ollama%20%7C%20Groq-purple)
![CI](https://github.com/AnushkaPatel-debug/CodeTrace/actions/workflows/ci.yml/badge.svg?branch=github-integration)

## Live Application

- [CodeTrace Web Application](https://codetrace-ai-eta.vercel.app)
- [API Documentation](https://codetrace-backend-pm0o.onrender.com/docs)

The hosted application is an authenticated preview.
Repository analysis is available to approved accounts.
Local development does not require authentication.

## Overview

CodeTrace is a software change intelligence platform that helps developers understand the potential impact of code modifications before deployment.

It combines GitHub repository analysis, static code parsing, dependency graphs, graph traversal algorithms, heuristic risk assessment, regression test prioritization and validated AI-assisted review plans.

Unlike a conventional Git diff, CodeTrace identifies function-level changes and traces their potential consequences across supported source files.

## Problem Statement

Modern software systems contain interconnected functions, classes and modules. A small modification can introduce unexpected regressions in dependent components.

Manually tracing these dependencies is time-consuming, while executing every regression test may be unnecessarily expensive.

CodeTrace addresses this problem by:

- Detecting function-level changes across Git revisions.
- Identifying potentially affected dependencies.
- Estimating change risk.
- Prioritizing relevant regression tests.
- Presenting review recommendations through an interactive dashboard.

## Key Features

### GitHub Integration

- Analyze public GitHub repositories.
- Compare branches, tags and commit revisions.
- Analyze GitHub pull requests with automatic revision resolution.
- Retrieve committed source files without executing repository code.

### Multi-Language Static Analysis

| Language | Function Analysis | Dependency Analysis | Test Prioritization |
|---|---|---|---|
| Python | Supported | Supported | Supported |
| JavaScript / JSX | Supported | Basic static resolution | Basic support |
| TypeScript / TSX | Supported | Basic static resolution | Basic support |

Python analysis uses the standard AST module.
JavaScript and TypeScript analysis use Tree-sitter.

### Dependency Intelligence

- Directed function dependency graphs using NetworkX.
- Cross-file dependency resolution.
- React JSX component relationships.
- Direct and indirect impact propagation using reverse breadth-first search.
- Interactive graph visualization and language filtering.

### Change Risk Assessment

CodeTrace calculates an explainable risk score using five weighted factors.

| Risk Factor | Weight |
|---|---:|
| Affected function percentage | 35% |
| Direct impact | 25% |
| Change severity | 20% |
| Propagation depth | 10% |
| Changed function percentage | 10% |

The risk score is a heuristic estimate, not a statistical probability of software failure.

### Regression Test Recommendations

Discovers supported test functions and prioritizes them according to:

- Dependencies on changed functions.
- Direct and indirect code impact.
- Newly added or modified tests.

Tests are classified into CRITICAL, HIGH and MEDIUM priority.

Unprioritized tests are not guaranteed safe to skip.

### Validated AI Review Plans

- Ollama with Qwen2.5-Coder for local AI inference.
- Groq for hosted AI inference.
- Constrained AI selection of review actions grounded in static analysis.
- Validation of selected actions.
- Deterministic fallback when AI is unavailable or invalid.
- In-memory AI response caching.

### Authenticated Cloud Preview

- Supabase authentication.
- Approved-account access.
- Per-user and shared usage quotas.
- Server-side report storage with expiration.
- Report ownership verification.
- Bounded Linux analysis workers.
- Non-root Docker execution.

## System Architecture

```mermaid
flowchart TD
    A[React Dashboard] --> B[FastAPI API]
    B --> C[Authentication and Usage Controls]
    C --> D[GitHub Repository or PR]
    D --> E[Static Analysis Worker]
    E --> F[Python AST and Tree-sitter]
    F --> G[Dependency Graph]
    G --> H[Impact Propagation]
    H --> I[Risk Assessment]
    H --> J[Test Recommendations]
    I --> K[Analysis Report]
    J --> K
    K --> L[Server Report Store]
    L --> M[AI Review Selection]
    M --> N[Validation and Fallback]
    K --> A
    N --> A
```

Authentication, report storage and the bounded worker apply to the hosted preview. Local mode supports direct analysis.

## Real Repository Analysis

### ItsDangerous — Release Comparison

Repository: https://github.com/pallets/itsdangerous

Base revision: `refs/tags/2.1.2`

Target revision: `refs/tags/2.2.0`

| Observed Metric | Result |
|---|---:|
| Production functions analyzed | 55 |
| Added functions | 4 |
| Modified functions | 39 |
| Deleted functions | 0 |
| Total changed functions | 43 |
| Potentially affected functions outside change set | 0 |
| Risk score | 21.08 / 100 |
| Risk category | LOW |

This analysis was successfully executed inside a local Docker container with a 512 MiB memory limit.

Results depend on the analyzed revisions and supported dependency patterns. A low risk score or zero detected indirect impact does not establish that a change is safe.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, Tailwind CSS |
| Visualization | React Flow |
| Backend | Python, FastAPI, Pydantic |
| Static Analysis | Python AST, Tree-sitter |
| Graph Algorithms | NetworkX, BFS |
| Version Control | Git, GitHub REST API |
| AI | Ollama, Qwen2.5-Coder, Groq |
| Authentication | Supabase |
| Deployment | Docker, Render, Vercel |
| CI | GitHub Actions |
| Testing | unittest, FastAPI TestClient |

## Getting Started

### Prerequisites

- Git
- Python 3.13
- Node.js and npm
- Ollama (optional for local AI insights)

### Clone the project

```bash
git clone -b github-integration https://github.com/AnushkaPatel-debug/CodeTrace.git
cd CodeTrace
```

### Start the backend

```bash
cd backend

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

PUBLIC_MODE=false LLM_PROVIDER=ollama \
python -m uvicorn app.main:app --reload --port 8001
```

### Start the frontend

In a separate terminal:

```bash
cd frontend
npm ci

VITE_PUBLIC_MODE=false npm run dev
```

Open http://localhost:5173.

### Optional local AI setup

Install and start Ollama, then download the model:

```bash
ollama pull qwen2.5-coder:3b
```

CodeTrace can still provide static analysis and deterministic review information when the AI provider is unavailable.

## Main API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Backend health |
| POST | `/api/v1/repository-report` | Repository or PR analysis |
| POST | `/api/v1/ai-explanation` | Local AI explanation |
| POST | `/api/v1/repository-ai-explanation` | Hosted AI explanation using a report ID |

Legacy local-file analysis endpoints are retained for local compatibility.

## Automated Testing

The current CI suite contains 94 automated tests covering repository analysis, dependency resolution, pull request integration, AI validation, security controls and multi-language analysis.

```bash
cd backend

PUBLIC_MODE=false LLM_PROVIDER=ollama python -m unittest \
test_repository_analysis \
test_repository_ai_explainer \
test_ai_engine \
test_github_pull_request \
test_repository_graph_resolution \
test_github_repository_security \
test_multilanguage_analysis \
test_public_security -v
```

GitHub Actions runs backend tests and builds the frontend automatically.

## Project Structure

```text
CodeTrace/
├── .github/workflows/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── services/
│   │   └── main.py
│   ├── requirements.txt
│   └── test_*.py
├── frontend/
│   ├── src/
│   ├── public/
│   └── vercel.json
├── docs/
├── Dockerfile.cloud
└── README.md
```

## Security and Deployment Limitations

The hosted preview includes authentication, request-size limits, authorization checks, usage quotas, temporary report storage and bounded analysis workers.

However:

- The worker shares its container with the backend.
- Worker process limits are not a complete security sandbox.
- Quotas, caches and temporary reports are process-local.
- Stored reports expire after 20 minutes.
- The hosted preview is limited to approved accounts.
- Unrestricted public workloads would require stronger resource isolation and distributed state management.

No API credentials are required for local static analysis of public GitHub repositories.

## Analysis Limitations

- Dynamic dispatch and runtime dependencies may remain unresolved.
- Frontend-to-backend HTTP dependencies are not automatically resolved.
- Complex JavaScript and TypeScript dependency patterns may not be detected.
- JavaScript test discovery supports basic test declarations, not every testing framework pattern.
- Test recommendations are based on static relationships, not runtime coverage.
- Automated AI validation does not guarantee complete factual accuracy.

## Roadmap

- Runtime test coverage integration.
- More comprehensive language and dependency resolution.
- Cross-service dependency analysis.
- Persistent analysis history.
- Automated pull request review integration.
- Stronger worker isolation for broader hosted access.

## Application Screenshots

Earlier interface screenshots are available in
[docs/screenshots](docs/screenshots).

See [architecture documentation](docs/ARCHITECTURE.md)
for additional technical background.

## Author

**Anushka Patel**

B.Tech — Computer Science and Engineering (AI & ML)

- [GitHub](https://github.com/AnushkaPatel-debug)
- [LinkedIn](https://www.linkedin.com/in/anushka-patel-570b29442)

---

CodeTrace — Making software changes more understandable, predictable and testable.