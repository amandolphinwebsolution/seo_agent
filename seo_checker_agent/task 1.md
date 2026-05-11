# task.md

# DAY 5 · SEO AGENT SYSTEM

## ✅ **COMPLETED: API Migration & UI Overhaul**

### **Issues Fixed:**
- ✅ **404 Progress Endpoint Error**: Fixed duplicate Handler methods in `run_agent.py`
- ✅ **Groq API Integration**: Successfully migrated from Anthropic to Groq
- ✅ **Progress Tracking**: Real-time progress updates working correctly
- ✅ **Professional UI**: Modern interface with step-by-step visualization
- ✅ **Enhanced PDF Reports**: Charts and professional formatting

### **Current Status:**
🟢 **System Fully Operational**
- Backend server running on `http://127.0.0.1:8765`
- Progress endpoint responding correctly
- Audit pipeline working end-to-end
- Frontend displaying professional results
- PDF generation with charts and tables

### **Test Results:**
```
✅ API Migration: Anthropic → Groq (SUCCESS)
✅ Progress Endpoint: /progress/{audit_id} (WORKING)
✅ Audit Pipeline: Complete analysis (SUCCESS)
✅ UI Display: Professional interface (READY)
✅ PDF Generation: Enhanced reports (READY)
```

### **How to Use:**
1. Start server: `python3 run_agent.py --serve --port 8765`
2. Open browser: `http://127.0.0.1:8765`
3. Enter URL or upload HTML file
4. Watch real-time progress
5. View professional results and download PDF

---

## Practical Task Document

## SEO Analysis Agent — Agentic AI Architecture + Planning + RAG

Dolphin Web Solution | Duration: 2–3 Hours | Jigar Joshi

---

# 01 · The Problem You Are Solving

Websites often suffer from poor SEO because of:

- Missing meta tags
- Poor heading hierarchy
- Broken internal links
- Slow loading speed
- Weak accessibility support
- Missing structured content
- Weak mobile optimization
- Security issues
- Missing image alt tags
- Poor keyword targeting

Developers manually inspect pages and repositories to identify SEO issues. This process is inconsistent and slow.

You will build an SEO Analysis Agent that:

- Accepts Website URL, GitHub Repository URL, or Local Folder as input
- Reads and analyzes the source
- Evaluates Technical SEO
- Evaluates On-Page SEO
- Evaluates Accessibility SEO
- Evaluates Security SEO
- Generates a scored report out of 100
- Generates actionable recommendations
- Exports a downloadable PDF report

The system must follow ONLY the architecture patterns learned in Day 1–Day 4.

No extra frameworks.
No autonomous architectures outside the learning pathway.

---

# 02 · What You Are Building

You are building a modular AI Agent System using:

- ReAct Agent Loop (Day 1)
- Typed Tool Registry (Day 2)
- Planner + Executor Separation (Day 3)
- RAG + ChromaDB Memory System (Day 4)

The final system includes:

| Layer                | Purpose                                |
| -------------------- | -------------------------------------- |
| Agent Loop           | Think → Act → Observe                  |
| Tool Registry        | Typed tool execution                   |
| Planner              | Generates ordered SEO analysis plan    |
| Executor             | Executes tasks sequentially            |
| Validator            | Validates LLM outputs and tool outputs |
| Memory + RAG         | Retrieves SEO best practices           |
| ChromaDB             | Stores SEO embeddings                  |
| CSV Task Tracker     | Tracks task execution status           |
| Frontend             | Input form + PDF download              |
| PDF Report Generator | Exports SEO audit                      |

---

# 03 · File Structure

Create this exact structure.

```text
seo_checker_agent/
│
├── agent.py
├── run_agent.py
├── .env
├── requirements.txt
│
├── tools/
│   ├── __init__.py
│   ├── models.py
│   ├── validators.py
│   ├── mock_data.py
│   ├── fetch_source.py
│   ├── parse_html.py
│   ├── analyze_seo.py
│   ├── report_writer.py
│   ├── registry.py
│   └── tool_schema.py
│
├── planner/
│   ├── __init__.py
│   ├── task_model.py
│   ├── planner_agent.py
│   ├── executor_agent.py
│   ├── validator.py
│   └── task_plan.csv
│
├── memory/
│   ├── __init__.py
│   ├── ingest.py
│   ├── retrieve.py
│   ├── cache.py
│   ├── chroma_db/
│   └── seo_docs/
│       ├── google_lighthouse.txt
│       ├── core_web_vitals.txt
│       ├── wcag_2_1.txt
│       └── seo_best_practices.txt
│
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── download.js
│
├── reports/
│   └── seo_report.pdf
│
└── sample_data/
    ├── sample.html
    └── sample_repo/
```

---

# 04 · SEO Checks To Implement

Your agent MUST implement all checks below.

---

## Technical SEO Checks

| Check                 | Description                 |
| --------------------- | --------------------------- |
| LCP                   | Largest Contentful Paint    |
| CLS                   | Cumulative Layout Shift     |
| TTFB                  | Time To First Byte          |
| Mobile Responsiveness | Mobile compatibility        |
| HTTPS                 | Secure connection           |
| Canonical Tag         | Canonical URL               |
| Sitemap               | sitemap.xml existence       |
| Robots.txt            | robots.txt existence        |
| Broken Links          | Internal broken links       |
| Page Speed            | Overall loading performance |

---

## On-Page SEO Checks

| Check              | Description              |
| ------------------ | ------------------------ |
| Title Tag          | Exists + optimal length  |
| Meta Description   | Exists + under 160 chars |
| H1 Structure       | Exactly one H1           |
| Heading Hierarchy  | Proper H1 → H2 → H3      |
| Keyword Density    | Balanced keyword usage   |
| Internal Links     | Internal navigation      |
| External Links     | Outbound references      |
| Image Alt Tags     | Missing alt attributes   |
| Structured Content | Content readability      |
| OpenGraph Tags     | Social metadata          |

---

## Accessibility SEO Checks

| Check               | Description               |
| ------------------- | ------------------------- |
| Alt Text            | Images require alt        |
| ARIA Labels         | Accessibility roles       |
| Color Contrast      | Accessibility readability |
| Semantic HTML       | Proper semantic structure |
| Keyboard Navigation | Interactive accessibility |

---

## Security SEO Checks

| Check           | Description          |
| --------------- | -------------------- |
| HTTPS Enabled   | SSL validation       |
| CSRF Protection | Form security        |
| XSS Risk        | Unsafe inputs        |
| Secure Headers  | Security headers     |
| Mixed Content   | HTTP assets on HTTPS |

---

# 05 · Typed Pydantic Models — tools/models.py

All tools MUST return typed Pydantic models.

```python
from pydantic import BaseModel, field_validator
from typing import List, Optional

class ToolResult(BaseModel):
    success: bool
    error: Optional[str] = None


class FetchSourceInput(BaseModel):
    source: str


class FetchSourceResult(ToolResult):
    source_type: Optional[str] = None
    content: Optional[str] = None


class ParsedSEOData(BaseModel):
    title: Optional[str]
    meta_description: Optional[str]
    headings: List[str]
    images_missing_alt: int
    internal_links: int
    external_links: int
    canonical_url: Optional[str]


class ParseHTMLResult(ToolResult):
    data: Optional[ParsedSEOData] = None


class SEOIssue(BaseModel):
    category: str
    issue: str
    severity: str
    suggestion: str


class SEOAnalysisResult(ToolResult):
    overall_score: int
    technical_score: int
    onpage_score: int
    accessibility_score: int
    security_score: int
    issues: List[SEOIssue]


class ReportResult(ToolResult):
    report_path: Optional[str] = None
```

---

# 06 · Validators — tools/validators.py

Validators are REQUIRED.

The system must validate:

- LLM plan structure
- Tool outputs
- SEO score range
- Priority levels
- Required fields
- HTML parsing results

Example:

```python
from pydantic import BaseModel, field_validator

class SEOScoreValidator(BaseModel):
    score: int

    @field_validator('score')
    def validate_score(cls, value):
        if value < 0 or value > 100:
            raise ValueError('SEO score must be between 0 and 100')
        return value
```

---

## Planner Validator

```python
class PlanStepValidator(BaseModel):
    step: int
    action: str
    tool: str
    params: dict
```

---

## LLM Response Validator

```python
def validate_llm_plan(plan: list):
    validated = []

    for step in plan:
        validated.append(PlanStepValidator(**step))

    return validated
```

---

# 07 · Tool Layer

Each tool has ONE responsibility.

---

## Tool 1 — fetch_source.py

Purpose:

- Fetch HTML from:
  - Website URL
  - GitHub Repository
  - Local Folder

Returns:

```python
FetchSourceResult
```

---

## Tool 2 — parse_html.py

Purpose:

- Parse HTML
- Extract SEO elements

Extract:

- title
- meta description
- headings
- image alt tags
- canonical URL
- links

Returns:

```python
ParseHTMLResult
```

---

## Tool 3 — analyze_seo.py

Purpose:

Analyze:

- Technical SEO
- On-page SEO
- Accessibility SEO
- Security SEO

Returns:

```python
SEOAnalysisResult
```

---

## Tool 4 — report_writer.py

Purpose:

- Generate structured SEO report
- Export PDF

Returns:

```python
ReportResult
```

---

# 08 · TOOL REGISTRY — REQUIRED STRUCTURE

## tools/tool_schema.py

```python
def get_agent_tools_schema():
    return [
        {
            "type": "function",
            "function": {
                "name": "fetch_source",
                "description": "Fetch website HTML, GitHub repository source, or local folder source.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "source": {
                            "type": "string",
                            "description": "Website URL, GitHub repository URL, or folder path."
                        }
                    },
                    "required": ["source"]
                }
            }
        },

        {
            "type": "function",
            "function": {
                "name": "parse_html",
                "description": "Parse HTML and extract SEO metadata.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "html": {
                            "type": "string",
                            "description": "Raw HTML content."
                        }
                    },
                    "required": ["html"]
                }
            }
        },

        {
            "type": "function",
            "function": {
                "name": "analyze_seo",
                "description": "Analyze SEO factors and generate SEO scores.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "parsed_data": {
                            "type": "object",
                            "description": "Parsed SEO metadata object."
                        }
                    },
                    "required": ["parsed_data"]
                }
            }
        },

        {
            "type": "function",
            "function": {
                "name": "report_writer",
                "description": "Generate PDF SEO audit report.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "analysis_result": {
                            "type": "object",
                            "description": "SEO analysis result object."
                        }
                    },
                    "required": ["analysis_result"]
                }
            }
        }
    ]
```

---

## tools/registry.py

```python
from tools.fetch_source import fetch_source
from tools.parse_html import parse_html
from tools.analyze_seo import analyze_seo
from tools.report_writer import report_writer

TOOL_REGISTRY = {
    "fetch_source": fetch_source,
    "parse_html": parse_html,
    "analyze_seo": analyze_seo,
    "report_writer": report_writer,
}
```

---

# 09 · ReAct Agent Loop — agent.py

The agent MUST follow:

Think → Act → Observe

Required flow:

1. Read task
2. Decide next tool
3. Call tool
4. Observe result
5. Store observations
6. Continue until completion
7. Stop at max_iterations

Rules:

- max_iterations = 20
- Observe step REQUIRED
- Tool outputs MUST be appended to messages
- stop_reason must equal end_turn

---

# 10 · LLM Integration — REQUIRED

LLM calls MUST exist where appropriate according to Day 1–Day 3 learning.

Use Claude API for:

- Planner generation
- ReAct reasoning
- SEO recommendation generation
- Report writing

---

## planner/planner_agent.py

```python
import anthropic
import json

client = anthropic.Anthropic()

PLANNER_PROMPT = '''
You are a planning agent.

Generate an ordered SEO analysis plan.

Return ONLY valid JSON.
'''

def run_planner(request: str):

    response = client.messages.create(
        model='claude-sonnet-4-5',
        system=PLANNER_PROMPT,
        max_tokens=1000,
        messages=[
            {
                "role": "user",
                "content": request
            }
        ]
    )

    plan = json.loads(response.content[0].text)

    return plan
```

---

# 11 · Planner + Executor System

Planner ONLY creates plans.

Executor ONLY executes plans.

Never mix responsibilities.

---

## planner/task_model.py

```python
from pydantic import BaseModel
from typing import Dict

class TaskStep(BaseModel):
    step: int
    action: str
    tool: str
    params: Dict
    status: str = 'Pending'
```

---

# 12 · CSV TASK TRACKING — REQUIRED

Planner MUST store the generated plan in CSV.

Executor MUST update status to Done.

---

## planner/task_plan.csv

```csv
step,action,tool,status
1,Fetch source,fetch_source,Pending
2,Parse HTML,parse_html,Pending
3,Analyze SEO,analyze_seo,Pending
4,Generate report,report_writer,Pending
```

---

## planner/planner_agent.py

```python
import csv

with open('planner/task_plan.csv', 'w', newline='') as file:
    writer = csv.writer(file)

    writer.writerow(['step', 'action', 'tool', 'status'])

    for step in plan:
        writer.writerow([
            step['step'],
            step['action'],
            step['tool'],
            'Pending'
        ])
```

---

## planner/executor_agent.py

```python
import pandas as pd

df = pd.read_csv('planner/task_plan.csv')

df.loc[df['step'] == step_num, 'status'] = 'Done'

df.to_csv('planner/task_plan.csv', index=False)
```

---

# 13 · Memory + RAG System

The SEO Agent MUST use:

- ChromaDB
- Embedding Cache
- Retrieval Scoring
- SEO Knowledge Base

---

# 14 · ChromaDB Integration

Use ChromaDB exactly like Day 4 architecture.

Responsibilities:

- Read SEO docs
- Chunk documents
- Create embeddings
- Store in ChromaDB
- Store metadata
- Use cache

Chunking:

- chunk_size = 300
- overlap = 60

Metadata:

- source filename
- chunk index
- char count

---

# 15 · Retrieval System — retrieve.py

```python
class RetrievalResult(BaseModel):
    chunks: list[str]
    sources: list[str]
    similarities: list[float]
    sufficient: bool
    warning: Optional[str]
```

confidence_threshold = 0.7

---

# 16 · Frontend

## frontend/index.html

```html
<form id="seoForm">
  <input type="text" name="url" placeholder="Website URL" />
  <input type="text" name="repo" placeholder="GitHub Repo URL" />
  <input type="file" name="htmlFile" />

  <button type="submit">Run SEO Audit</button>
</form>

<button id="downloadBtn">Download SEO Report (PDF)</button>
```

---

# 17 · PDF Report Structure

Sections:

1. Executive Summary
2. Technical SEO
3. On-Page SEO
4. Accessibility
5. Security
6. Recommendations

Recommendations MUST come from RAG retrieval.

---

# 18 · SEO Score Weighting

| Category      | Weight |
| ------------- | ------ |
| Technical SEO | 35     |
| On-Page SEO   | 35     |
| Accessibility | 15     |
| Security      | 15     |

---

# 19 · Completion Criteria

You have completed the task when:

1. Agent runs end-to-end
2. ReAct loop works correctly
3. Planner creates plan
4. CSV task tracker updates statuses
5. Executor executes tasks sequentially
6. Validators validate outputs
7. Typed Pydantic models are used
8. TOOL_REGISTRY works correctly
9. ChromaDB stores embeddings
10. RAG retrieves SEO recommendations
11. PDF report exports successfully
12. SEO score generated out of 100
13. Frontend accepts URL/repo/folder input
14. Existing failures return success=False
15. stop_reason equals end_turn

---

# 20 · Common Mistakes To Avoid

| Mistake                   | Why It Breaks                      |
| ------------------------- | ---------------------------------- |
| Returning raw dicts       | Agent loses typed guarantees       |
| No validators             | Invalid LLM outputs crash executor |
| No CSV updates            | Cannot track execution state       |
| Planner calling tools     | Breaks architecture separation     |
| Executor making decisions | Violates Day 3 architecture        |
| No Observe step           | Agent repeats actions              |
| No ChromaDB               | Missing Day 4 memory architecture  |
| No cache                  | Re-embedding wastes resources      |
| No max_iterations         | Infinite loop risk                 |

---

# 21 · Extension Tasks

After the base system works:

- Add keyword clustering
- Add multi-page crawling
- Add sitemap generation
- Add competitor SEO comparison
- Add historical SEO tracking
- Add retry queue
- Add report diffing
- Add async execution
- Add screenshot capture
- Add Lighthouse integration
