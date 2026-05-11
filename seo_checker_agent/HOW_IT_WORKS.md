# SEO Agent - How It Works (Simple Explanation)

## 🎯 The Big Picture

Your SEO Agent is an **AI-powered website analyzer** that:
1. Takes a website URL, GitHub repo, or local file
2. Extracts all important SEO elements
3. Checks them against best practices
4. Generates a scored report (0-100)

---

## 🏗️ Architecture Overview

Think of it as a **factory with different departments**:

```
INPUT (Website) 
    ↓
┌─────────────────────────────────────────┐
│ DEPARTMENT 1: FETCH (Downloads content) │
└─────────────────┬───────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│ DEPARTMENT 2: PARSE (Extracts elements) │
└─────────────────┬───────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│ DEPARTMENT 3: ANALYZE (Audits content)  │
│  ├─ Technical SEO                       │
│  ├─ On-Page SEO                         │
│  ├─ Accessibility                       │
│  └─ Security                            │
└─────────────────┬───────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│ DEPARTMENT 4: REPORT (Creates PDF)      │
└─────────────────┬───────────────────────┘
                  ↓
OUTPUT (PDF Report with Score)
```

---

## 📊 What Each Department Does

### **Department 1: FETCH** (Get the content)

**Job:** Downloads the HTML from your source

**Works like:**
- If it's a website URL → Downloads the HTML via HTTP
- If it's a GitHub repo → Finds and downloads index.html
- If it's a local file → Reads the file from disk

**Also measures:** How fast the server responds (TTFB)

**Output:** Raw HTML content + response time

---

### **Department 2: PARSE** (Extract & Organize)

**Job:** Reads the HTML and extracts important elements

**Extracts:**
- Title tag (`<title>`)
- Meta descriptions (`<meta name="description">`)
- Keywords (`<meta name="keywords">`)
- All headings (H1, H2, H3...)
- All links (internal & external)
- All images + alt text
- Structured data (JSON-LD, microdata)

**Think of it as:** Breaking down a document into chapters

**Output:** Structured data with all elements organized

---

### **Department 3: ANALYZE** (Audit & Score)

**Job:** Checks the extracted data against SEO best practices

**Has 4 Audit Modules:**

#### **Module 1: Technical SEO** (40 points)
```
Checks:
├─ Is heading structure correct? (H1 → H2 → H3)
├─ How often is the main keyword repeated?
├─ How fast does the page load?
├─ Are internal links working?
└─ Is URL structure friendly?

Example:
  Heading structure: ✅ Correct
  Keyword density: ⚠️ Too low
  Page speed: ✅ Fast (200ms)
  Link validity: ✅ All work
  Result: 78/100
```

#### **Module 2: On-Page SEO** (40 points)
```
Checks:
├─ Title tag length (should be 50-60 chars)
├─ Meta description length (should be 150-160 chars)
├─ Is there an H1 tag? Is it unique?
├─ Content structure (good use of headings?)
└─ Do images have alt text?

Example:
  Title: "Buy Premium Coffee Online" (32 chars) ⚠️ Too short
  Meta desc: "We sell premium coffee beans from around the world" ✅ Good
  H1 tag: ✅ Present
  Images with alt: 8/10 ⚠️ Missing 2
  Result: 85/100
```

#### **Module 3: Accessibility** (40 points)
```
Checks (WCAG 2.1 Standards):
├─ Does it use semantic HTML? (<main>, <nav>, <header>)
├─ Do buttons have ARIA labels?
├─ Do colors have enough contrast?
├─ Are form inputs properly labeled?
└─ Can you navigate with keyboard only?

Example:
  Semantic HTML: ✅ Good
  ARIA labels: ⚠️ Missing on 3 buttons
  Color contrast: ✅ Meets standard
  Form labels: ✅ All present
  Keyboard nav: ✅ Works
  Result: 72/100
```

#### **Module 4: Security** (40 points)
```
Checks:
├─ Is the site using HTTPS?
├─ Are security headers present?
├─ Is structured data valid?
├─ Any obvious security issues?
└─ CSP (Content Security Policy) headers?

Example:
  HTTPS: ✅ Yes
  Security headers: ✅ Most present
  Structured data: ✅ Valid JSON-LD
  Security issues: ✅ None detected
  Result: 90/100
```

**Final Calculation:**
```
Overall Score = (Technical + OnPage + Accessibility + Security) ÷ 4
              = (78 + 85 + 72 + 90) ÷ 4
              = 325 ÷ 4
              = 81/100 ✅
```

**Output:** Score breakdown + list of issues + suggestions

---

### **Department 4: REPORT** (Create deliverable)

**Job:** Combines all findings into a professional PDF report

**PDF Contains:**
- 📈 Scores chart
- 📋 Issues list (with severity levels)
- 💡 Specific recommendations
- ⏰ Timestamp & audit details

**Output:** `reports/seo_report.pdf`

---

## 🧠 The "Brain" - AI Planning

There are **2 modes** for running the pipeline:

### **Mode 1: Planner-Executor** (Step-by-step)
```
USER INPUT
    ↓
PLANNER (Claude AI) creates a task list:
  ├─ Step 1: Run fetch_source
  ├─ Step 2: Run parse_html
  ├─ Step 3: Run analyze_seo
  └─ Step 4: Run report_writer
    ↓
EXECUTOR runs each step in order
    ↓
REPORT
```

**Like:** Cooking with a recipe

**Advantages:**
- Predictable
- Easy to debug
- Can recover from errors
- Track progress step-by-step

### **Mode 2: ReAct** (AI decides)
```
USER INPUT
    ↓
GROQ AI (Limited tool support)
    ↓
Note: Groq doesn't support advanced tool calling like Anthropic
    ↓
Falls back to full pipeline approach
    ↓
REPORT
```

**Like:** Cooking with an experienced chef

**Advantages:**
- More flexible
- Handles edge cases
- Skips unnecessary steps
- Better decision making

---

## 💾 Memory System (RAG)

The agent has a "knowledge base" of SEO best practices:

```
memory/seo_docs/
├─ core_web_vitals.txt        (Google's performance metrics)
├─ google_lighthouse.txt        (Lighthouse scoring)
├─ seo_best_practices.txt       (Industry standards)
└─ wcag_2_1.txt                (Accessibility guidelines)
```

When planning or analyzing, Claude can **query this knowledge base** to make better decisions.

**Example:**
- Claude asks: "What's the recommended title length?"
- Memory system returns: "50-60 characters"
- Claude uses this in analysis

---

## 🔄 Data Flow Through the System

```
Step 1: fetch_source returns
{
  "success": true,
  "content": "<html>...</html>",
  "ttfb_ms": 234
}
    ↓
    Stored in STATE: state["html"] = "<html>..."

Step 2: parse_html reads state["html"] and returns
{
  "success": true,
  "data": {
    "title": "My Website",
    "headings": ["H1: Welcome", "H2: About", "H2: Services"],
    ...
  }
}
    ↓
    Stored in STATE: state["parsed"] = {...}

Step 3: analyze_seo reads state["parsed"] and returns
{
  "success": true,
  "technical_score": 78,
  "onpage_score": 85,
  ...
}
    ↓
    Stored in STATE: state["analysis"] = {...}

Step 4: report_writer reads state["analysis"] and returns
{
  "success": true,
  "report_path": "reports/seo_report.pdf"
}
```

---

## 📋 Tracking Progress

The system saves progress to a CSV file:

**File:** `planner/task_plan.csv`

```
step,action,tool,status
1,Fetch source,fetch_source,Done
2,Parse HTML,parse_html,Done
3,Analyze SEO,analyze_seo,Done
4,Write Report,report_writer,Done
```

Each tool updates the status:
- `Pending` - Not started
- `Done` - Completed successfully
- `Failed: <error>` - Failed with error description

---

## ⚙️ How to Use It

### **Command Line**
```bash
# Audit a website
python run_agent.py audit --source https://example.com

# Output: Prints JSON with scores, then creates PDF
```

### **Web Interface**
```bash
# Start server
python run_agent.py --serve --port 8765

# Visit: http://127.0.0.1:8765
# Enter URL, click "Analyze", download PDF
```

### **API**
```bash
# HTTP POST to /audit endpoint
curl -X POST http://localhost:8765/audit \
  -H "Content-Type: application/json" \
  -d '{"source": "https://example.com"}'
```

---

## 🎯 Example: Running an Audit

### **Input:**
```bash
python run_agent.py audit --source https://example.com
```

### **What Happens:**

**Second 0-1:** Fetch
```
Downloading https://example.com...
✅ Got HTML (45 KB)
TTFB: 234ms
```

**Second 1-2:** Parse
```
Extracting elements...
✅ Title: "Example Website"
✅ Found 12 headings
✅ Found 25 links
✅ Found 8 images (all have alt text)
```

**Second 2-3:** Analyze
```
Running audits...

Technical: 78/100
  ⚠️ Keyword density too low
  ✅ Page loads fast

On-Page: 85/100
  ✅ Title good
  ⚠️ Meta description too short

Accessibility: 72/100
  ⚠️ 3 buttons missing ARIA labels
  ✅ Color contrast OK

Security: 90/100
  ✅ HTTPS enabled
  ✅ CSP headers present
```

**Second 3-4:** Report
```
Creating PDF...
✅ Report saved to: reports/seo_report.pdf
```

### **Output:**
```json
{
  "success": true,
  "analysis": {
    "overall_score": 81,
    "technical_score": 78,
    "onpage_score": 85,
    "accessibility_score": 72,
    "security_score": 90,
    "issues": [
      {
        "category": "Technical",
        "issue": "Keyword density too low",
        "severity": "Warning",
        "suggestion": "Increase primary keyword usage to 1-2%"
      },
      ...
    ]
  },
  "report_path": "reports/seo_report.pdf"
}
```

---

## 🚀 Performance

| Operation | Time |
|-----------|------|
| Fetch URL | 0.5-2s (depends on server) |
| Parse HTML | 50-100ms |
| Analyze | 100-200ms |
| Report writing | 500ms-1s |
| **Total** | **1-4 seconds** |

---

## 🔍 What Gets Checked

### **Technical SEO Checks:**
```
✅ Heading hierarchy (H1 → H2 → H3)
✅ Keyword density (target: 1-2%)
✅ Page load time (target: < 1000ms)
✅ Internal link structure
✅ URL format (should be descriptive)
✅ Canonicalization
```

### **On-Page SEO Checks:**
```
✅ Title tag (50-60 chars optimal)
✅ Meta description (150-160 chars optimal)
✅ H1 tag (should have exactly one)
✅ Image alt text (all images)
✅ Content structure (logical heading flow)
✅ Readability (paragraphs, lists, etc.)
```

### **Accessibility Checks:**
```
✅ Semantic HTML (<main>, <nav>, <header>, etc.)
✅ ARIA labels (for interactive elements)
✅ Color contrast (WCAG AA standard)
✅ Form labels (every input labeled)
✅ Keyboard navigation
✅ Skip links (for screen readers)
```

### **Security Checks:**
```
✅ HTTPS/SSL certificate
✅ Security headers (X-Frame-Options, etc.)
✅ Structured data validity
✅ Inline script detection
✅ CSP headers
```

---

## 💡 Key Concepts

| Term | Meaning |
|------|---------|
| **TTFB** | Time To First Byte - how fast server responds |
| **SEO** | Search Engine Optimization - making site discoverable |
| **WCAG** | Web Content Accessibility Guidelines - accessibility standards |
| **Meta tags** | Information about the page (title, description, keywords) |
| **Semantic HTML** | HTML that describes its content (`<nav>`, `<main>`, etc.) |
| **Structured data** | Machine-readable data (JSON-LD) for search engines |
| **Alt text** | Text description for images (for accessibility) |
| **Heading hierarchy** | Logical order of headings (H1, then H2, then H3, etc.) |
| **Keyword density** | How often a keyword appears relative to total words |
| **ARIA** | Accessible Rich Internet Applications - accessibility markup |

---

## � **NEW: Professional Web Interface**

The SEO Agent now features a beautiful, modern web interface that shows real-time progress and professional results.

### **What You See:**

#### **1. Modern Landing Page**
```
┌─────────────────────────────────────────────────┐
│  🎯 SEO Audit Agent - Professional SEO Analysis │
│                                                 │
│  ┌─────────────────────────────────────────┐    │
│  │ Audit Configuration                     │    │
│  │ ├─ 🌐 Website URL                       │    │
│  │ ├─ 📦 GitHub Repository                 │    │
│  │ ├─ 📁 Local Path                        │    │
│  │ └─ 📄 Upload HTML File                  │    │
│  └─────────────────────────────────────────┘    │
│                                                 │
│  ┌─────────────────────────────────────────┐    │
│  │ How It Works                            │    │
│  │ ├─ 🧠 Planning                          │    │
│  │ ├─ ☁️  Fetching Content                  │    │
│  │ ├─ 📄 Parsing HTML                      │    │
│  │ ├─ 🔍 Analyzing SEO                     │    │
│  │ └─ 📋 Generating Report                 │    │
│  └─────────────────────────────────────────┘    │
└─────────────────────────────────────────────────┘
```

#### **2. Real-Time Progress Tracking**
```
┌─────────────────────────────────────────────────┐
│ 📋 Audit Progress                    [Running]  │
│                                                 │
│ ✅ Planning          AI creates audit strategy  │
│ 🔄 Fetching          Downloading HTML content   │
│ ⏳ Parsing           Extracting SEO elements    │
│ ⏳ Analyzing         Running 4 audit modules    │
│ ⏳ Reporting         Generating PDF report      │
└─────────────────────────────────────────────────┘
```

#### **3. Professional Results Display**
```
┌─────────────────────────────────────────────────┐
│ 📊 Audit Results                                │
│                                                 │
│ ┌───┐ ┌───┐ ┌───┐ ┌───┐ ┌───┐                   │
│ │81 │ │78 │ │85 │ │72 │ │90 │                   │
│ │Overall│ │Tech│ │On- │ │Acc │ │Sec │           │
│ │Score │ │SEO │ │Page│ │ess │ │uri │           │
│ │      │ │    │ │SEO │ │ibil│ │ty  │           │
│ └─────┘ └────┘ └────┘ └────┘ └────┘           │
│                                                 │
│ 🚨 Issues Found                                 │
│ ├─ 🔴 CRITICAL: Missing H1 tag                 │
│ ├─ 🟡 WARNING: Title too short                 │
│ └─ 🔵 INFO: Consider adding meta keywords     │
│                                                 │
│ 💡 Suggestions:                                │
│    • Add unique H1 tag to main content         │
│    • Expand title to 50-60 characters          │
│    • Remove unused meta keywords               │
└─────────────────────────────────────────────────┘
```

#### **4. Enhanced PDF Report**
```
Professional PDF with:
├─ Executive summary with overall score
├─ Visual bar chart of category scores
├─ Detailed issue breakdown by severity
├─ AI-powered recommendations from knowledge base
├─ Color-coded formatting and proper typography
└─ Company branding and timestamp
```

1. **Understand the flow** - Read this document
2. **Run a test** - Try: `python run_agent.py audit --source sample_data/sample.html`
3. **Check the report** - Open `reports/seo_report.pdf`
4. **Review the CSV** - Check `planner/task_plan.csv` to see execution progress
5. **Try your site** - Audit your own website
6. **Experiment** - Try different modes and inputs

---

## 🔧 Customization

You can modify the audit rules in:
```
tools/analyze_seo.py
```

Example: Change the "good" title length from 50-60 to 45-70:
```python
# Line in analyze_seo.py
if len(title) < 45 or len(title) > 70:
    # Issue found
```

---

## 🐛 Debugging

If something fails:

1. **Check the CSV file:**
   ```bash
   cat planner/task_plan.csv
   ```
   Look for status with "Failed" and the error message.

2. **Check internet (for URLs):**
   ```bash
   curl https://example.com > /dev/null
   ```

3. **Check the HTML format (for files):**
   ```bash
   cat your_file.html | head -20
   ```

4. **Run just one tool:**
   ```python
   from tools.fetch_source import fetch_source
   result = fetch_source("https://example.com")
   print(result)
   ```

---

## 📚 Further Reading

- [SEO_AGENT_FLOW.md](SEO_AGENT_FLOW.md) - Detailed technical flow
- [TESTING_GUIDE.md](TESTING_GUIDE.md) - How to test each component
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Quick command reference

