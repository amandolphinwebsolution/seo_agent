# SEO AI Agent Flow and Architecture Diagrams

This document reflects the current implementation in `seo_checker_agent/`.

## 1. End-to-End Flow

```mermaid
flowchart TD
    A[User Input] --> B{Entry Mode}
    B -->|CLI audit| C[run_agent.py]
    B -->|CLI react| C
    B -->|HTTP POST /audit| C
    B -->|HTTP POST /react| C
    B -->|Frontend UI| C

    C --> D[ensure_collection_ingested]
    D --> E[Load SEO docs into ChromaDB if missing]

    C --> F[run_planner]
    F --> G{GROQ_API_KEY available?}
    G -->|Yes| H[Groq planner generates JSON task plan]
    G -->|No or error| I[Fallback default 4-step plan]
    H --> J[write_plan_to_csv]
    I --> J

    J --> K{Mode}
    K -->|audit| L[execute_plan]
    K -->|react| M[run_react_agent]
    M --> N{Groq available?}
    N -->|Yes| O[Fallback to run_full_pipeline]
    N -->|No| P[Return error]
    O --> L

    L --> Q[fetch_source]
    Q --> R[parse_html]
    R --> S[analyze_seo]
    S --> T[report_writer]
    T --> U[reports/seo_report.pdf]

    T --> V[retrieve_for_query]
    V --> W[ChromaDB SEO knowledge chunks]
    W --> U
```

## 2. Runtime Sequence

```mermaid
sequenceDiagram
    participant User
    participant FE as Frontend / CLI
    participant API as run_agent.py
    participant Mem as memory.ingest
    participant Planner as planner_agent
    participant Exec as executor_agent
    participant Fetch as fetch_source
    participant Parse as parse_html
    participant Analyze as analyze_seo
    participant Report as report_writer
    participant RAG as memory.retrieve

    User->>FE: submit source (URL / GitHub / local path / HTML)
    FE->>API: /audit or CLI audit
    API->>Mem: ensure_collection_ingested()
    Mem-->>API: ChromaDB ready
    API->>Planner: run_planner(request)
    Planner-->>API: plan steps
    API->>Planner: write_plan_to_csv(plan)
    API->>Exec: execute_plan(source)
    Exec->>Fetch: fetch_source(source)
    Fetch-->>Exec: html + source_type + ttfb_ms
    Exec->>Parse: parse_html(html, base_url)
    Parse-->>Exec: ParsedSEOData
    Exec->>Analyze: analyze_seo(parsed_data, raw_html, ttfb_ms)
    Analyze-->>Exec: scores + issues
    Exec->>Report: report_writer(analysis_result)
    Report->>RAG: retrieve_for_query(issue summary)
    RAG-->>Report: relevant SEO guidance chunks
    Report-->>Exec: seo_report.pdf path
    Exec-->>API: final result JSON
    API-->>FE: success + report path / progress state
```

## 3. Component Architecture

```mermaid
flowchart LR
    subgraph Interfaces
        UI[frontend/index.html + app.js]
        CLI[CLI commands]
        HTTP[HTTP endpoints]
    end

    subgraph Orchestration
        RA[run_agent.py]
        PA[planner/planner_agent.py]
        EA[planner/executor_agent.py]
        AG[agent.py]
    end

    subgraph Tools
        FS[tools/fetch_source.py]
        PH[tools/parse_html.py]
        AS[tools/analyze_seo.py]
        RW[tools/report_writer.py]
        REG[tools/registry.py]
        MOD[tools/models.py]
        VAL[tools/validators.py]
        MOCK[tools/mock_data.py]
    end

    subgraph Memory_RAG
        ING[memory/ingest.py]
        RET[memory/retrieve.py]
        DOCS[memory/seo_docs/*.txt]
        CHROMA[(ChromaDB)]
    end

    subgraph Outputs
        CSV[planner/task_plan.csv]
        PDF[reports/seo_report.pdf]
        PROG[in-memory audit_progress]
    end

    UI --> RA
    CLI --> RA
    HTTP --> RA

    RA --> ING
    ING --> DOCS
    ING --> CHROMA

    RA --> PA
    PA --> CSV
    RA --> EA
    RA --> AG
    AG --> RA

    EA --> REG
    REG --> FS
    REG --> PH
    REG --> AS
    REG --> RW

    FS --> MOD
    PH --> MOD
    AS --> MOD
    RW --> MOD

    PH --> VAL
    AS --> VAL
    AS --> MOCK
    RW --> RET
    RET --> CHROMA

    EA --> PDF
    RA --> PROG
```

## 4. Tool Pipeline Detail

```mermaid
flowchart TD
    A[fetch_source] --> B{Source type}
    B -->|Website URL| C[HTTP fetch with TTFB tracking]
    B -->|GitHub repo URL| D[Try raw index.html or README.md]
    B -->|Local file| E[Read .html/.htm file]
    B -->|Local folder| F[Find preferred index.html]

    C --> G[Raw HTML]
    D --> G
    E --> G
    F --> G

    G --> H[parse_html]
    H --> I[Extract title/meta/headings]
    H --> J[Count links/images/alt issues]
    H --> K[Detect canonical/viewport/OG/ARIA]
    H --> L[Detect security hints]

    I --> M[ParsedSEOData]
    J --> M
    K --> M
    L --> M

    M --> N[analyze_seo]
    N --> O[Technical score]
    N --> P[On-page score]
    N --> Q[Accessibility score]
    N --> R[Security score]
    N --> S[Issue list]

    O --> T[Weighted overall score]
    P --> T
    Q --> T
    R --> T
    S --> U[report_writer]
    T --> U

    U --> V[PDF tables + bar chart + issues]
    U --> W[RAG recommendations]
    V --> X[seo_report.pdf]
    W --> X
```

## 5. Notes About Actual Behavior

- The `react` path is not a true tool-calling ReAct agent yet. In `agent.py`, it falls back to `run_full_pipeline(...)` when Groq is available.
- The planner can use Groq, but execution is deterministic and sequential through the registered tools.
- RAG is used at report generation time, not during SEO scoring itself.
- Progress tracking exists only in memory inside `run_agent.py` for the HTTP flow.
