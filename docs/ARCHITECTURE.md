# CodeTrace — System Architecture

## 1. Architecture Overview

CodeTrace is a full-stack static code analysis platform designed to identify function-level changes, potential dependency impacts and regression test priorities across GitHub revisions.

```mermaid
flowchart LR
    A[React Dashboard] --> B[FastAPI]
    B --> C[Authentication and Quotas]
    C --> D[Analysis Worker]
    D --> E[GitHub and Git]
    E --> F[Language Parsers]
    F --> G[Dependency Graph]
    G --> H[Impact Analysis]
    H --> I[Report Generation]
    I --> J[AI Review Engine]
    I --> A
    J --> A
```

## 2. Repository Acquisition

The GitHub integration supports public repositories and pull requests.

Selected revisions are retrieved into temporary bare Git repositories. Source files are read from Git objects without checking out or executing analyzed application code.

Repository URLs and revision references are validated. Git operations use timeouts, output limits and monitored repository-size limits.

## 3. Static Analysis

The Python engine uses the standard AST module.

JavaScript, JSX, TypeScript and TSX use Tree-sitter.

The analysis engine extracts supported functions, identifies changes between revisions and resolves supported static dependency relationships.

Unresolved calls are retained as analysis limitations rather than treated as verified dependencies.

## 4. Dependency Graph and Impact Propagation

NetworkX represents functions as graph nodes and resolved dependencies as directed edges.

Reverse breadth-first search traces callers that may be impacted by changed functions.

Both base and target revision graphs contribute to impact analysis.

Impact distances distinguish direct dependencies from deeper potential propagation.

## 5. Risk Assessment

Risk assessment combines five weighted factors:

- Affected function percentage: 35%
- Direct impact: 25%
- Change severity: 20%
- Propagation depth: 10%
- Changed function percentage: 10%

Scores support developer review and prioritization. They are not statistical probabilities of failure.

## 6. Regression Test Prioritization

Supported test declarations are identified and evaluated against changed and potentially affected production functions.

Tests are prioritized as CRITICAL, HIGH or MEDIUM based on detected dependency relationships and test changes.

Static recommendations do not replace runtime coverage information or full regression testing.

## 7. AI Review Engine

The repository AI engine constructs review actions from authoritative analysis results.

The language model selects action identifiers rather than generating unrestricted analysis facts.

Selections are validated before rendering. Invalid responses or unavailable providers activate a deterministic fallback.

Ollama supports local inference, while Groq supports hosted inference.

## 8. Hosted Preview Security

The hosted preview uses Supabase authentication and an approved-user allowlist.

The backend verifies user identity before protected analysis requests are accepted.

Initial limits include:

| Control | Limit |
|---|---|
| Repository requests per user | 5 per hour |
| Shared repository requests | 20 per hour |
| AI explanation requests per user | 5 per hour |
| Shared AI explanation requests | 20 per hour |
| Concurrent hosted analyses | 1 |
| Report expiration | 20 minutes |

Reports are generated server-side and associated with the authenticated owner's ID.

The hosted AI endpoint accepts a report identifier rather than an arbitrary client-supplied analysis report.

Quota and report storage are bounded, in-memory and process-local.

## 9. Worker Resource Controls

Hosted repository analysis runs in a separate Linux process group.

Resource controls include:

- 110-second overall worker timeout.
- 30 seconds of CPU time per process.
- 320 MiB virtual address-space limit per process.
- 128 MiB monitored Git repository-size limit.
- Restricted subprocess environment.
- Temporary workspace cleanup.

The worker does not receive the backend's AI or Supabase credentials through its environment.

These controls reduce resource-exhaustion risks but do not provide a complete security sandbox. The worker shares the backend container, and process limits do not guarantee aggregate workload limits.

## 10. Deployment Architecture

```mermaid
flowchart TD
    U[User Browser] --> V[Vercel React Frontend]
    V --> S[Supabase Authentication]
    V --> R[Render FastAPI Backend]
    R --> S
    R --> W[Bounded Analysis Worker]
    W --> G[Public GitHub Repository]
    R --> T[Temporary Report Storage]
    R --> A[Groq AI Provider]
```

The hosted deployment is a controlled, single-instance portfolio preview.

Local development supports repository analysis without mandatory authentication and uses Ollama when available.

## 11. Continuous Integration

GitHub Actions verifies the selected backend test suite and frontend build.

The suite covers analysis correctness, dependency resolution, pull request handling, AI validation, caching, security and multi-language support.

## 12. Future Architecture Improvements

- Separate workload isolation and stronger network restrictions.
- Distributed quotas and persistent report storage.
- Runtime coverage integration.
- Broader language and framework support.
- Cross-service dependency tracing.

## Design Principle

CodeTrace provides evidence-based decision support rather than guarantees about software correctness or safe test omission.