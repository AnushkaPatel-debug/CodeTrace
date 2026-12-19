# CodeTrace

### AI-Powered Code Change Impact Analysis & Regression Test Recommendation Platform

**Change with confidence. Ship without surprises.**

![Python](https://img.shields.io/badge/Python-3.13-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![React](https://img.shields.io/badge/React-Frontend-61DAFB)
![Docker](https://img.shields.io/badge/Docker-Containerized-blue)
![Tests](https://img.shields.io/badge/Tests-132%20Passed-brightgreen)
![AI](https://img.shields.io/badge/AI-Ollama-purple)

## Overview

CodeTrace is an intelligent software change analysis platform that helps developers understand the potential consequences of code modifications before deployment.

It combines static code analysis, graph algorithms, Git history, heuristic risk assessment and locally hosted large language models to identify potentially affected functions and recommend relevant regression tests.

## Problem Statement

In complex software systems, modifying a single function can indirectly affect multiple dependent components. Manually identifying these dependencies is time-consuming, while running every regression test can consume unnecessary resources.

CodeTrace addresses this problem by automatically detecting changed functions, tracing dependency relationships, estimating change risk and prioritizing relevant tests.

## Key Features

- **AST-Based Static Analysis:** Extracts Python functions, classes, imports and function calls without executing the analyzed source code.
- **Dependency Graph Construction:** Builds directed function dependency graphs using NetworkX.
- **Change Impact Analysis:** Uses reverse breadth-first search to identify direct and indirect dependencies.
- **Git Integration:** Detects added, modified and deleted functions across committed revisions.
- **Risk Assessment:** Calculates explainable risk scores using five weighted factors.
- **Regression Test Recommendation:** Prioritizes relevant tests based on changed and affected functions.
- **AI-Powered Insights:** Generates natural-language explanations using Qwen2.5-Coder through Ollama.
- **AI Output Validation:** Checks generated explanations against static analysis results, with deterministic fallback.
- **Intelligent Caching:** Implements thread-safe LRU caching with time-based expiration.
- **Interactive Dashboard:** Visualizes dependencies, risk scores, Git changes and test recommendations.
- **Containerized Deployment:** Uses Docker, Docker Compose and Nginx.
## Application Screenshots

### Landing Page
![Landing Page](docs/screenshots/landing.png)

### Analysis Dashboard
![Overview](docs/screenshots/overview.png)

### Code Analysis Workspace
![Analysis](docs/screenshots/analysis.png)

### Interactive Dependency Graph
![Dependency Graph](docs/screenshots/dependency-graph.png)

### Risk Assessment
![Risk Analysis](docs/screenshots/risk-analysis.png)

### Regression Test Recommendations
![Test Recommendations](docs/screenshots/test-recommendations.png)

### AI-Powered Insights
![AI Insights](docs/screenshots/ai-insights.png)

## Performance Benchmarks

| Metric | Measured Result |
|---|---:|
| Automated tests passed | 132/132 |
| Test pass rate | 100% |
| Backend test execution time | 2.771 seconds |
| Median static analysis latency | 190.15 ms |
| Median uncached AI latency | 21.85 seconds |
| Median cached AI latency | 0.379 ms |
| Repeated AI latency reduction | 99.998% |
| Main JavaScript chunk reduction | 49.56% |
| Potential test reduction in demo | 25% |
| Frontend Docker image disk usage | 103 MB |

Benchmarks were measured locally on an Apple M1 MacBook Air using a sample Python repository. AI cache benchmarks measure service-level latency, not complete browser request latency. Test reduction represents potential test selection savings rather than measured execution-time savings.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, Tailwind CSS |
| Graph Visualization | React Flow |
| Code Editor | Monaco Editor |
| Backend | Python, FastAPI, Pydantic |
| Static Analysis | Python AST |
| Graph Algorithms | NetworkX, BFS |
| Version Control | Git |
| Artificial Intelligence | Ollama, Qwen2.5-Coder 3B |
| Optimization | LRU-TTL Cache, Lazy Loading |
| Deployment | Docker, Docker Compose, Nginx |
| Testing | Python unittest, FastAPI TestClient |

## System Architecture

```mermaid
flowchart TD
    A[React Dashboard] --> B[Nginx Reverse Proxy]
    B --> C[FastAPI Backend]
    C --> D[Git Change Detector]
    D --> E[AST Parser]
    E --> F[Dependency Graph]
    F --> G[Impact Analysis]
    G --> H[Risk Assessment]
    G --> I[Test Recommendation]
    H --> J[Analysis Report]
    I --> J
    J --> K[AI Explanation Engine]
    K --> L[LRU TTL Cache]
    K --> M[Ollama LLM]
    M --> N[Output Validator]
    N --> O[Validated or Fallback Explanation]
    J --> A
    O --> A
```

## How It Works

1. The user specifies a Python file and two Git revisions.
2. CodeTrace retrieves the corresponding source code and detects changes.
3. The AST parser extracts functions and call relationships.
4. NetworkX constructs dependency graphs for both revisions.
5. Reverse BFS identifies potentially affected functions.
6. The risk engine calculates a weighted risk score.
7. The recommendation engine prioritizes relevant regression tests.
8. Static results are displayed immediately while AI explanations are generated independently.

## Example Analysis

Consider the following function dependency chain:

```text
place_order() → checkout() → payment()
```

When the payment function changes, CodeTrace identifies:

| Function | Classification |
|---|---|
| payment | Modified |
| checkout | Direct impact |
| place_order | Indirect impact |
| refund | Unaffected in the static graph |

**Example analysis results:**

- Total functions: 4
- Modified functions: 1
- Potentially affected functions: 2
- Risk score: 50.5/100
- Risk level: MEDIUM
- Recommended tests: 3 out of 4
- Potential test reduction: 25%

## Risk Assessment Model

| Risk Factor | Weight |
|---|---:|
| Affected function percentage | 35% |
| Direct impact | 25% |
| Change severity | 20% |
| Propagation depth | 10% |
| Changed function percentage | 10% |

Risk categories:

- LOW: 0 to below 30
- MEDIUM: 30 to below 60
- HIGH: 60 to below 80
- CRITICAL: 80 to 100

The risk score is an explainable heuristic, not a statistical probability of software failure.

## Getting Started

### Prerequisites

- Git 2.28 or newer
- Bash
- Docker Desktop with Docker Compose
- Ollama

### 1. Clone the repository

```bash
git clone https://github.com/AnushkaPatel-debug/CodeTrace.git
cd CodeTrace
```

### 2. Download the AI model

```bash
ollama pull qwen2.5-coder:3b
```

Ensure Ollama is running on the host machine.

### 3. Create the demo repository

```bash
chmod +x scripts/setup_demo.sh
./scripts/setup_demo.sh
```

### 4. Start the application

```bash
docker compose up -d --build
```

### 5. Open CodeTrace

```text
http://localhost:8080
```

Launch the workspace, load the sample inputs and run the analysis.

### Stop the application

```bash
docker compose down
```

The supplied Docker configuration targets local Docker Desktop environments. Other environments may require adjustments to Ollama connectivity and repository paths.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Backend health check |
| POST | /api/v1/analyze | AST analysis |
| POST | /api/v1/graph | Dependency graph |
| POST | /api/v1/impact | Single-function impact |
| POST | /api/v1/impact/multiple | Multiple-function impact |
| POST | /api/v1/complete-report | Complete static report |
| POST | /api/v1/intelligent-report | Static report with AI explanation |
| POST | /api/v1/ai-explanation | Independent AI explanation |

## Project Structure

```text
CodeTrace/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── models/
│   │   ├── services/
│   │   └── main.py
│   ├── Dockerfile
│   ├── requirements.txt
│   └── test_*.py
├── frontend/
│   ├── src/
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── scripts/
│   └── setup_demo.sh
├── docs/
├── compose.yaml
└── README.md
```

## Automated Testing

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s . -p "test_*.py" -v
```

The test suite covers AST parsing, dependency graphs, circular dependencies, Git changes, impact propagation, risk calculations, test recommendations, API validation, AI fallback and cache behavior.

## Security Considerations

- Backend runs as a non-root container user.
- Analyzed Git repository is mounted with read-only permissions.
- Backend is not directly exposed through a published host port.
- Repository file paths and Git revisions are validated.
- Unnecessary backend Linux capabilities are removed.
- Frontend access is restricted to localhost.

## Current Limitations

- Static analysis currently focuses on individual Python files.
- Dynamic dispatch and cross-module dependencies may not be fully resolved.
- Test recommendations are based on static relationships rather than runtime coverage.
- AI validation is heuristic and cannot guarantee complete factual accuracy.
- AI cache is in-memory and process-local.
- The current deployment is local and does not include production authentication.

CodeTrace assists developers with regression test prioritization; it does not guarantee that unselected tests can safely be skipped.

## Future Enhancements

- Repository-wide dependency analysis
- Multi-language support
- GitHub pull request integration
- CI/CD pipeline integration
- Runtime test coverage integration
- Historical risk tracking
- Authenticated cloud deployment

## Author

**Anushka Patel**

B.Tech — Computer Science and Engineering (AI & ML)

- [GitHub](https://github.com/AnushkaPatel-debug)
- [LinkedIn](https://www.linkedin.com/in/anushka-patel-570b29442)

---

CodeTrace — Making software changes more understandable, predictable and testable.