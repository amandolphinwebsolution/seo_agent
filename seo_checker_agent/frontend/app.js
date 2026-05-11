// SEO Audit Agent Frontend
class SEOAuditApp {
  constructor() {
    this.currentStep = null;
    this.auditResults = null;
    this.init();
  }

  init() {
    this.bindEvents();
    this.resetUI();
  }

  bindEvents() {
    const form = document.getElementById("seoForm");
    const auditBtn = document.getElementById("auditBtn");

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      this.startAudit();
    });
  }

  resetUI() {
    // Hide progress and results sections
    document.getElementById("progressSection").classList.add("hidden");
    document.getElementById("resultsSection").classList.add("hidden");
    document.getElementById("downloadSection").classList.add("hidden");
    document.getElementById("planSummary").classList.add("hidden");
    document.getElementById("planList").innerHTML = "";
    document.getElementById("plannerLlmBadge").className = "plan-badge no-llm";
    document.getElementById("plannerLlmBadge").textContent = "Planner: Waiting";
    document.getElementById("planSummaryNote").textContent = "";

    // Reset all steps to idle
    document.querySelectorAll(".step").forEach(step => {
      step.className = "step idle";
    });

    // Reset status badge
    document.getElementById("overallStatus").className = "status-badge status-idle";
    document.getElementById("overallStatus").textContent = "Ready";

    // Reset button
    const auditBtn = document.getElementById("auditBtn");
    auditBtn.disabled = false;
    auditBtn.innerHTML = '<i class="fas fa-play"></i> Start SEO Audit';
  }

  async startAudit() {
    const form = document.getElementById("seoForm");
    const auditBtn = document.getElementById("auditBtn");
    const source = this.getSource(form);

    if (!source) {
      this.showError("Please enter a URL, repository, local path, or upload an HTML file.");
      return;
    }

    // Disable button and show loading
    auditBtn.disabled = true;
    auditBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Starting Audit...';

    // Reset UI
    this.resetUI();

    // Show progress section
    document.getElementById("progressSection").classList.remove("hidden");
    document.getElementById("overallStatus").className = "status-badge status-running";
    document.getElementById("overallStatus").textContent = "Running";

    try {
      // Start audit with progress tracking
      await this.runAuditWithProgress(source);
    } catch (error) {
      this.showError("Audit failed: " + error.message);
      document.getElementById("overallStatus").className = "status-badge status-error";
      document.getElementById("overallStatus").textContent = "Failed";
    } finally {
      auditBtn.disabled = false;
      auditBtn.innerHTML = '<i class="fas fa-play"></i> Start SEO Audit';
    }
  }

  getSource(form) {
    const url = form.url.value.trim();
    const repo = form.repo.value.trim();
    const folder = form.folder.value.trim();
    const fileInput = document.getElementById("htmlFile");

    if (url) return url;
    if (repo) return repo;
    if (folder) return folder;
    if (fileInput.files && fileInput.files[0]) return "uploaded_file";
    return "";
  }

  async runAuditWithProgress(source) {
    const results = await this.runActualAudit(source);

    // Show results
    this.displayResults(results);

    // Show download section
    document.getElementById("downloadSection").classList.remove("hidden");

    // Update final status
    document.getElementById("overallStatus").className = "status-badge status-success";
    document.getElementById("overallStatus").textContent = "Complete";
  }

  async updateStepProgress(stepId, status) {
    const stepElement = document.querySelector(`[data-step="${stepId}"]`);
    if (stepElement) {
      stepElement.className = `step ${status}`;
    }
  }

  async runActualAudit(source) {
    const form = document.getElementById("seoForm");
    const fileInput = document.getElementById("htmlFile");

    // Generate unique audit ID
    const auditId = `audit_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;

    let body;
    if (fileInput.files && fileInput.files[0]) {
      const text = await fileInput.files[0].text();
      body = JSON.stringify({ html: text, audit_id: auditId });
    } else {
      body = JSON.stringify({ source, audit_id: auditId });
    }

    // Start the audit
    const startResponse = await fetch("/audit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body,
    });

    if (!startResponse.ok) {
      throw new Error(`HTTP ${startResponse.status}: ${startResponse.statusText}`);
    }

    const startData = await startResponse.json();
    if (!startData.success) {
      throw new Error(startData.error || "Failed to start audit");
    }

    // Poll for progress
    return await this.pollProgress(auditId);
  }

  async pollProgress(auditId) {
    const maxAttempts = 120; // 2 minutes max
    const pollInterval = 1000; // 1 second

    for (let attempt = 0; attempt < maxAttempts; attempt++) {
      try {
        const response = await fetch(`/progress/${auditId}`);
        if (!response.ok) {
          throw new Error(`Progress check failed: ${response.status}`);
        }

        const progress = await response.json();

        // Update UI with current progress
        this.updateProgressUI(progress);

        // Check if completed
        if (progress.result) {
          if (progress.result.success) {
            return progress.result;
          } else {
            throw new Error(progress.result.error || "Audit failed");
          }
        }

        // Wait before next poll
        await this.delay(pollInterval);

      } catch (error) {
        console.error("Progress polling error:", error);
        // Continue polling on error
        await this.delay(pollInterval);
      }
    }

    throw new Error("Audit timed out");
  }

  updateProgressUI(progress) {
    const stepMap = {
      "idle": "idle",
      "planning": "planning",
      "fetching": "fetching",
      "parsing": "parsing",
      "analyzing": "analyzing",
      "reporting": "reporting",
      "completed": "reporting",
      "error": "error"
    };

    // Update step statuses
    document.querySelectorAll(".step").forEach(step => {
      const stepName = step.getAttribute("data-step");
      const expectedStep = stepMap[progress.current_step] || "idle";

      if (stepName === expectedStep && !["idle", "completed", "error"].includes(progress.current_step)) {
        step.className = "step active";
      } else if (progress.completed_steps.includes(stepName) || (progress.current_step === "completed" && stepName === "reporting")) {
        step.className = "step completed";
      } else if (progress.current_step === "error" && stepName === expectedStep) {
        step.className = "step error";
      } else {
        step.className = "step idle";
      }
    });

    this.renderPlan(progress.plan);

    // Update status badge
    const statusBadge = document.getElementById("overallStatus");
    const statusMap = {
      "idle": "status-idle",
      "planning": "status-running",
      "fetching": "status-running",
      "parsing": "status-running",
      "analyzing": "status-running",
      "reporting": "status-running",
      "completed": "status-success",
      "error": "status-error"
    };

    statusBadge.className = `status-badge ${statusMap[progress.current_step] || "status-idle"}`;
    statusBadge.textContent = this.formatStatusMessage(progress);
  }

  formatStatusMessage(progress) {
    const messages = {
      "idle": "Ready",
      "planning": progress.message || "Planning audit strategy...",
      "fetching": "Fetching content...",
      "parsing": "Parsing HTML structure...",
      "analyzing": "Running SEO analysis...",
      "reporting": "Generating report...",
      "completed": "Audit completed!",
      "error": progress.message || "Error occurred"
    };

    return messages[progress.current_step] || progress.message || "Processing...";
  }

  renderPlan(plan) {
    const planSummary = document.getElementById("planSummary");
    const planList = document.getElementById("planList");
    const plannerLlmBadge = document.getElementById("plannerLlmBadge");
    const planSummaryNote = document.getElementById("planSummaryNote");

    if (!plan || !plan.steps || plan.steps.length === 0) {
      planSummary.classList.add("hidden");
      planList.innerHTML = "";
      plannerLlmBadge.className = "plan-badge no-llm";
      plannerLlmBadge.textContent = "Planner: Waiting";
      planSummaryNote.textContent = "";
      return;
    }

    planSummary.classList.remove("hidden");
    plannerLlmBadge.className = `plan-badge ${plan.planner_used_llm ? "llm" : "no-llm"}`;
    plannerLlmBadge.textContent = plan.planner_used_llm ? "Planner: LLM Created" : "Planner: Fallback Plan";
    planSummaryNote.innerHTML = this.formatPlannerNote(plan);

    planList.innerHTML = plan.steps.map(step => `
      <div class="plan-item">
        <div class="plan-item-main">
          <div class="plan-item-title">Step ${step.step}: ${this.escapeHtml(step.action)}</div>
          <div class="plan-item-meta">Tool: ${this.escapeHtml(step.tool)} · Executed after planning</div>
        </div>
        <span class="plan-badge ${step.uses_llm ? "llm" : "code"}">${step.uses_llm ? "LLM Step" : "Code Execution"}</span>
      </div>
    `).join("");
  }

  escapeHtml(value) {
    return String(value ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }

  formatPlannerNote(plan) {
    const model = this.escapeHtml(plan.planner_model || "unknown");
    if (plan.planner_used_llm) {
      return `<strong>Flow:</strong> The LLM creates the plan first, then the system executes each step.<br><strong>Planner model:</strong> ${model}`;
    }

    const reason = this.escapeHtml(plan.planner_error || "LLM planner failed and the default plan was used.");
    return `<strong>Flow:</strong> The agent tried to create the plan with the LLM, then executed a fallback plan with code.<br><strong>Fallback reason:</strong> ${reason}<br><strong>Planner model:</strong> ${model}`;
  }

  displayResults(data) {
    // Show results section
    document.getElementById("resultsSection").classList.remove("hidden");

    // Display scores
    this.displayScores(data.analysis);

    // Display issues
    this.displayIssues(data.analysis.issues);
  }

  displayScores(analysis) {
    const scoreOverview = document.getElementById("scoreOverview");

    const scores = [
      { label: "Overall Score", value: analysis.overall_score, class: "score-overall" },
      { label: "Technical SEO", value: analysis.technical_score, class: "score-technical" },
      { label: "On-Page SEO", value: analysis.onpage_score, class: "score-onpage" },
      { label: "Accessibility", value: analysis.accessibility_score, class: "score-accessibility" },
      { label: "Security", value: analysis.security_score, class: "score-security" }
    ];

    scoreOverview.innerHTML = scores.map(score => `
      <div class="score-card">
        <div class="score-value ${score.class}">${score.value}</div>
        <div class="score-label">${score.label}</div>
      </div>
    `).join("");
  }

  displayIssues(issues) {
    const issuesList = document.getElementById("issuesList");

    if (!issues || issues.length === 0) {
      issuesList.innerHTML = `
        <div class="issue-item issue-info">
          <div class="issue-header">
            <span class="issue-category">No Issues Found</span>
            <span class="issue-severity severity-info">Info</span>
          </div>
          <div class="issue-text">Great! No SEO issues were detected.</div>
        </div>
      `;
      return;
    }

    const severityMap = {
      "Critical": "issue-critical",
      "Warning": "issue-warning",
      "Info": "issue-info"
    };

    const severityBadgeMap = {
      "Critical": "severity-critical",
      "Warning": "severity-warning",
      "Info": "severity-info"
    };

    issuesList.innerHTML = issues.map(issue => `
      <div class="issue-item ${severityMap[issue.severity] || 'issue-info'}">
        <div class="issue-header">
          <span class="issue-category">${issue.category}</span>
          <span class="issue-severity ${severityBadgeMap[issue.severity] || 'severity-info'}">${issue.severity}</span>
        </div>
        <div class="issue-text">${issue.issue}</div>
        <div class="issue-suggestion">${issue.suggestion}</div>
      </div>
    `).join("");
  }

  showError(message) {
    // Create a temporary error message
    const errorDiv = document.createElement("div");
    errorDiv.style.cssText = `
      position: fixed;
      top: 20px;
      right: 20px;
      background: #fee2e2;
      color: #dc2626;
      padding: 15px 20px;
      border-radius: 8px;
      box-shadow: 0 4px 12px rgba(0,0,0,0.15);
      z-index: 1000;
      max-width: 400px;
    `;
    errorDiv.innerHTML = `<i class="fas fa-exclamation-circle"></i> ${message}`;

    document.body.appendChild(errorDiv);

    setTimeout(() => {
      errorDiv.remove();
    }, 5000);
  }

  delay(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
  }
}

// Initialize the app when DOM is loaded
document.addEventListener("DOMContentLoaded", () => {
  new SEOAuditApp();
});
