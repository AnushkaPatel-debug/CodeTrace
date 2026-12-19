# CodeTrace — System Architecture

## 1. Architectural Overview

CodeTrace follows a modular, layered client-server architecture that separates presentation, API communication, static analysis, graph processing, risk assessment and AI explanation.

```mermaid
flowchart TD
    A[React Dashboard] --> B[Nginx]
    B --> C[FastAPI]
    C --> D[Git Diff Analyzer]
    D --> E[AST Parser]
    E --> F[Dependency Graph]
    F --> G[Reverse BFS Impact Analyzer]
    G --> H[Risk Analyzer]
    G --> I[Test Recommender]
    H --> J[Static Analysis Report]
    I --> J
    J --> A
    A --> K[AI Explanation API]
    K --> L{Cache Hit?}
    L -->|Yes| M[Cached Explanation]
    L -->|No| N[Ollama LLM]
    N --> O[Output Validator]
    O -->|Valid| P[Cache Response]
    O -->|Invalid| Q[Deterministic Fallback]
    M --> A
    P --> A
    Q --> A
```

## 2. Core Backend Components

| Component | Responsibility |
|---|---|
| ASTParser | Extracts Python source code structure |
| DependencyGraph | Constructs directed function relationships |
| ImpactAnalyzer | Identifies potentially affected functions |
| GitDiffAnalyzer | Retrieves committed changes and source revisions |
| ChangeDetector | Classifies changes and coordinates analysis |
| RiskAnalyzer | Calculates weighted heuristic risk scores |
| TestRecommender | Prioritizes relevant regression tests |
| PromptBuilder | Constructs structured AI prompts |
| OutputValidator | Checks AI explanations against analysis data |
| FallbackExplainer | Generates deterministic explanations |
| LLMService | Communicates with Ollama |
| AIExplainer | Coordinates AI generation and validation |
| AICache | Stores validated explanations temporarily |

## 3. Dependency Graph and Impact Propagation

Functions are represented as graph vertices. Directed edges represent function calls.

For example:

```text
place_order → checkout → payment
```

When payment changes, CodeTrace traverses the graph in reverse:

```text
payment → checkout → place_order
```

Breadth-first search identifies affected functions according to their shortest dependency distance.

- Distance 1: Direct impact
- Distance greater than 1: Indirect impact

A visited collection prevents infinite traversal in circular dependencies.

### Algorithm Complexity

| Operation | Complexity |
|---|---|
| AST traversal | O(N) |
| Graph traversal using BFS | O(V + E) |
| Graph storage | O(V + E) |
| BFS auxiliary space | O(V) |
| LRU cache lookup | Average O(1) |

N represents AST nodes, V represents graph vertices and E represents graph edges. These complexities describe individual operations, not the complete analysis pipeline.

## 4. Risk Assessment

The risk engine combines five normalized factors.

Risk Score = 0.35A + 0.25D + 0.20S + 0.10P + 0.10C

Where:

- A: Affected function percentage
- D: Direct impact percentage
- S: Change severity
- P: Propagation depth score
- C: Changed function percentage

For the demonstration repository:

| Factor | Weighted Contribution |
|---|---:|
| Affected functions | 17.5 |
| Direct impact | 12.5 |
| Change severity | 14.0 |
| Propagation depth | 4.0 |
| Changed functions | 2.5 |
| Total | 50.5 |

The resulting classification is MEDIUM risk.

This is a deterministic heuristic, not a trained machine learning prediction.

## 5. Regression Test Recommendation

CodeTrace parses supplied test source code and identifies calls to changed or affected functions.

| Relationship | Priority |
|---|---|
| Changed function | CRITICAL |
| Directly affected function | HIGH |
| Indirectly affected function | MEDIUM |
| No detected relationship | LOW |

Recommendations assist test prioritization but do not replace complete regression testing.

## 6. AI Architecture

The AI subsystem uses Qwen2.5-Coder 3B through Ollama.

The language model explains results rather than calculating the dependency graph or risk score.

The AI pipeline consists of:

1. Structured context extraction.
2. Prompt construction.
3. Cache lookup.
4. Local LLM generation on cache miss.
5. Output validation.
6. Deterministic fallback when necessary.
7. Caching of valid responses.

The validator checks expected sections, function names, risk values, impact classifications and test priorities. Semantic inaccuracies may still occur.

## 7. Cache Design

The cache combines Least Recently Used eviction with Time to Live expiration.

- Maximum entries: 100
- Expiration: 3600 seconds
- Cache key: SHA-256 hash of prompt, model and cache version
- Thread synchronization: Lock
- Data protection: Deep copying

The cache is process-local and is cleared when the backend restarts.

## 8. Frontend Architecture

The React frontend separates application pages, dashboard components, reusable UI components and API services.

The dashboard provides:

- Analysis workspace
- Overview
- Git change visualization
- Interactive dependency graph
- Risk assessment
- Regression test recommendations
- AI insights

Static analysis and AI explanation requests are separated so users can explore results while the AI model generates an explanation.

Lazy loading reduces the main JavaScript bundle chunk.

## 9. Deployment Architecture

```mermaid
flowchart TD
    A[Browser localhost:8080] --> B[Nginx Container]
    B --> C[FastAPI Container port 8001]
    C --> D[Read-only Git Repository]
    C --> E[Host Ollama port 11434]
```

Docker Compose manages the frontend and backend services.

The frontend uses a multi-stage Docker build with Node.js for compilation and Nginx for runtime serving.

The backend runs under a non-root user with restricted Linux capabilities.

Ollama runs separately on the host machine.

## 10. Engineering Decisions

| Decision | Reason |
|---|---|
| AST instead of regular expressions | Structured source code analysis |
| Directed graphs | Representation of function call relationships |
| Reverse BFS | Dependency impact and shortest distances |
| FastAPI | Typed request validation and API documentation |
| Local LLM | Reduced dependence on external AI services |
| Deterministic fallback | Continued availability when AI fails |
| LRU-TTL cache | Reduced repeated inference latency |
| Independent AI requests | Improved perceived responsiveness |
| Docker Compose | Reproducible multi-service deployment |
| Nginx | Static asset serving and reverse proxying |

## 11. Technical Limitations

- Analysis currently focuses on individual Python files.
- Dynamic calls and cross-module relationships are not fully resolved.
- Risk scores are heuristic rather than empirically calibrated.
- Test recommendations do not use runtime coverage.
- AI output validation cannot guarantee semantic correctness.
- Client-supplied AI report data requires stronger validation before public deployment.
- The current deployment does not include authentication or distributed caching.

## 12. Future Scalability

Potential improvements include repository-wide dependency indexing, incremental analysis, distributed caching, background task queues, runtime coverage integration, authenticated APIs and CI/CD integration.

These are proposed extensions rather than currently implemented features.