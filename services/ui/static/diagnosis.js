/**
 * CloudGraph AI Investigation Diagnosis component.
 * Triggers backend investigations and parses the consensus recommendations.
 */
document.addEventListener("DOMContentLoaded", () => {
  const escapeHtml = window.CloudGraph.escapeHtml;
  const rcaOutput = document.getElementById("rca-output");
  const isDiagnosisPage = !!rcaOutput;

  if (!isDiagnosisPage) return;

  // Trigger Investigation / Root Cause Analysis
  async function runInvestigation() {
    let settings = {};
    try {
      const res = await fetch(`${window.CloudGraph.API_BASE}/api/v1/settings`);
      const data = await res.json();
      if (data.status === "success" && data.settings) {
        settings = data.settings;
      }
    } catch (err) {
      console.error("Failed to fetch settings:", err);
    }

    if (!settings.provider) {
      if (typeof window.CloudGraph.showToast === "function") {
        window.CloudGraph.showToast(
          "No LLM provider connected. Configure one on the Settings page to set one up.",
          "error",
        );
      }
      return;
    }

    if (rcaOutput) {
      rcaOutput.innerHTML = `
                <div class="empty-state">
                    <div class="spinner"></div>
                    <p>Running multi-agent diagnostics... Scanning log history... Analyzing metrics correlation...</p>
                </div>`;
    }
    try {
      const res = await fetch(
        `${window.CloudGraph.API_BASE}/api/v1/investigations/trigger`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            namespace: "cloudgraph-system",
          }),
        },
      );
      const data = await res.json();
      if (data.status === "success" && data.results.length > 0) {
        renderRCA(data.results);
        window.CloudGraph.fetchGraph();

        const usedFallback = data.results.some(
          (r) =>
            (r.generation_source && r.generation_source !== "llm") ||
            (Array.isArray(r.failed_agents) && r.failed_agents.length > 0),
        );
        if (usedFallback && typeof window.CloudGraph.showToast === "function") {
          window.CloudGraph.showToast(
            "Some findings used the rule-based fallback, not your connected " +
              "model — the provider may be unreachable, rate-limited, or " +
              "slow to respond. Check the Settings page.",
            "error",
          );
        }
      }
    } catch (err) {
      if (rcaOutput) {
        rcaOutput.innerHTML = `<div class="empty-state"><p class="log-level-error">Investigation failed: ${escapeHtml(err.message)}</p></div>`;
      }
    }
  }

  // Render RCA report cards in a two-pane layout with list and toggleable details
  function renderRCA(results) {
    if (!rcaOutput) return;
    if (results.length === 0) return;

    // Build the grid wrapper
    rcaOutput.innerHTML = `
      <div class="diagnostic-container">
        <div class="diagnostic-sidebar">
          <div class="diagnostic-sidebar-title">Discovered Issues (${results.length})</div>
          <div class="incident-list" id="incident-list-container" style="display: flex; flex-direction: column; gap: 8px;">
            <!-- Rendered list items -->
          </div>
        </div>
        <div class="diagnostic-detail-pane" id="incident-detail-container">
          <!-- Rendered active incident details -->
        </div>
      </div>
    `;

    const listContainer = document.getElementById("incident-list-container");
    const detailContainer = document.getElementById(
      "incident-detail-container",
    );

    function selectIncident(index) {
      // Highlight active sidebar item
      const items = listContainer.querySelectorAll(".incident-list-item");
      items.forEach((item, i) => {
        item.classList.toggle("active", i === index);
      });

      const res = results[index];
      const severityClass =
        res.severity === "CRITICAL"
          ? "rca-badge-critical"
          : res.severity === "HIGH"
            ? "rca-badge-high"
            : "rca-badge-healthy";
      const logsHtml =
        res.error_logs && res.error_logs.length > 0
          ? `<div class="rca-block">
                     <div class="rca-block-title">Anomalous Telemetry Signals</div>
                     <div class="rca-logs">
                       ${res.error_logs.map((log) => `<div class="rca-log-item">${escapeHtml(log)}</div>`).join("")}
                     </div>
                   </div>`
          : "";

      const evidenceItems =
        Array.isArray(res.relevant_evidence) && res.relevant_evidence.length > 0
          ? res.relevant_evidence
              .map((item) => {
                const confPercent = item.confidence
                  ? ` (Confidence: ${Math.round(item.confidence * 100)}%)`
                  : "";
                return `
                    <div class="evidence-item">
                        <div class="evidence-item-title">${escapeHtml(item.label)}${confPercent}</div>
                        <div class="evidence-item-detail">${escapeHtml(item.detail)}</div>
                        ${item.messages ? `<div class="evidence-item-messages">${item.messages.map((msg) => `<span class="evidence-msg">${escapeHtml(msg)}</span>`).join("")}</div>` : ""}
                    </div>
                `;
              })
              .join("")
          : '<div class="evidence-item"><div class="evidence-item-title">No graph evidence returned yet</div><div class="evidence-item-detail">The current topology does not have additional evidence for this incident.</div></div>';

      const verdictLabels = {
        supported: "Supported",
        contradicted: "Contradicted",
        not_enough_evidence: "Not enough evidence",
      };
      const claimStateClasses = {
        supported: "claim-card-supported",
        contradicted: "claim-card-unsupported",
      };
      const claimsHtml =
        res.claim_scoring && res.claim_scoring.unsupported_claim_rate === null
          ? "<div class='empty-state'><p>Claim scoring failed, so these findings are unchecked.</p></div>"
          : res.claim_scoring && Array.isArray(res.claim_scoring.claims)
            ? res.claim_scoring.claims
                .map((claim) => {
                  const claimStateClass =
                    claimStateClasses[claim.verdict] || "";
                  return `
                    <div class="claim-card ${claimStateClass}">
                        <div class="claim-card-title">${escapeHtml(claim.text)}</div>
                        <div class="claim-card-meta">
                            <span class="claim-pill">${escapeHtml(claim.claim_type)}</span>
                            <span class="claim-pill ${claim.verdict === "contradicted" ? "claim-pill-warning" : ""}">${escapeHtml(verdictLabels[claim.verdict] || claim.verdict)}</span>
                        </div>
                        <div class="claim-support-detail">${escapeHtml(claim.reason)}</div>
                        <div class="claim-card-support">
                            ${
                              Array.isArray(claim.supporting_evidence) &&
                              claim.supporting_evidence.length > 0
                                ? claim.supporting_evidence
                                    .map(
                                      (evidence) => `
                                    <div class="claim-support-item">
                                        <span class="claim-support-label">${escapeHtml(evidence.label)}</span>
                                        <span class="claim-support-detail">${escapeHtml(evidence.text || evidence.name)}</span>
                                    </div>
                                `,
                                    )
                                    .join("")
                                : '<div class="claim-support-empty">No matching record.</div>'
                            }
                        </div>
                    </div>
                `;
                })
                .join("")
            : "<div class='empty-state'><p>No claim provenance available.</p></div>";

      // 0 means that it could not be worked out. No number is made up for it.
      const percent = (value) => Math.round((Number(value) || 0) * 100);
      const shown = (value) =>
        percent(value) ? `${percent(value)}%` : "not known";
      const rcConf = percent(res.root_cause_confidence);
      const recConf = percent(res.recommendation_confidence);

      detailContainer.innerHTML = `
        <div class="rca-header">
            <span class="rca-badge ${severityClass}">${escapeHtml(res.severity)}</span>
            <h3 class="rca-title">${escapeHtml(res.title)}</h3>
        </div>

        <div class="rca-confidence-container">
            <div class="rca-confidence-badge">
                <span class="rca-conf-label">Root Cause Confidence:</span>
                <div class="rca-conf-bar-bg">
                    <div class="rca-conf-bar-fill" style="width: ${rcConf}%; background: linear-gradient(90deg, #3b82f6, #60a5fa);"></div>
                </div>
                <span class="rca-conf-val">${shown(res.root_cause_confidence)}</span>
            </div>
            <div class="rca-confidence-badge">
                <span class="rca-conf-label">Remediation Confidence:</span>
                <div class="rca-conf-bar-bg">
                    <div class="rca-conf-bar-fill" style="width: ${recConf}%; background: linear-gradient(90deg, #10b981, #34d399);"></div>
                </div>
                <span class="rca-conf-val">${shown(res.recommendation_confidence)}</span>
            </div>
        </div>

        <div class="rca-block">
            <div class="rca-block-title">Identified Root Cause</div>
            <div class="rca-block-body">${escapeHtml(res.cause)}</div>
        </div>

        ${logsHtml}

        <div class="rca-block">
            <div class="rca-block-title" style="color: #a5b4fc;">Relevant Evidence</div>
            <div class="evidence-list">
                ${evidenceItems}
            </div>
        </div>

        <div class="rca-block">
            <div class="rca-block-title" style="color: #a5b4fc;">Claim Provenance</div>
            <div class="claim-list">
                ${claimsHtml}
            </div>
        </div>

        <div class="rca-block rca-remediation" style="margin-top: 12px;">
            <div class="rca-block-title" style="color: #a5b4fc;">Remediation Recommendation</div>
            <div class="rca-block-body">${escapeHtml(res.remediation)}</div>
        </div>
      `;
    }

    // Render list items on the sidebar
    results.forEach((res, index) => {
      const severityClass =
        res.severity === "CRITICAL"
          ? "rca-badge-critical"
          : res.severity === "HIGH"
            ? "rca-badge-high"
            : "rca-badge-healthy";

      const podName = res.id || res.title.split(" ").pop() || "Service";

      const item = document.createElement("div");
      item.className = "incident-list-item";
      item.innerHTML = `
        <div class="incident-item-header">
          <span class="incident-item-name">${escapeHtml(podName)}</span>
          <span class="rca-badge ${severityClass}" style="font-size: 8px; padding: 2px 4px;">${escapeHtml(res.severity)}</span>
        </div>
        <div class="incident-item-title">${escapeHtml(res.title)}</div>
      `;

      item.addEventListener("click", () => selectIncident(index));
      listContainer.appendChild(item);
    });

    // Select the first incident by default
    selectIncident(0);
  }

  // Register investigation capability globally
  window.CloudGraph.runInvestigation = runInvestigation;

  // Context Explorer page behavior
  const contextQuery = document.getElementById("context-query");
  const btnContextCompare = document.getElementById("btn-context-compare");
  const contextOutput = document.getElementById("context-comparison-output");
  const tabInvestigation = document.getElementById("tab-investigation");
  const tabContextExplorer = document.getElementById("tab-context-explorer");
  const investigationPanel = document.getElementById("investigation-panel");
  const contextExplorerPanel = document.getElementById(
    "context-explorer-panel",
  );
  const viewToggle = document.getElementById("context-view-toggle");
  let activeContextView = "payload";

  function setActiveTab(tab) {
    if (tabInvestigation) {
      tabInvestigation.classList.toggle(
        "tab-button-active",
        tab === "investigation",
      );
    }
    if (tabContextExplorer) {
      tabContextExplorer.classList.toggle(
        "tab-button-active",
        tab === "context-explorer",
      );
    }
    if (investigationPanel) {
      investigationPanel.classList.toggle("hidden", tab !== "investigation");
    }
    if (contextExplorerPanel) {
      contextExplorerPanel.classList.toggle(
        "hidden",
        tab !== "context-explorer",
      );
    }
  }

  if (tabInvestigation) {
    tabInvestigation.addEventListener("click", () =>
      setActiveTab("investigation"),
    );
  }
  if (tabContextExplorer) {
    tabContextExplorer.addEventListener("click", () =>
      setActiveTab("context-explorer"),
    );
  }

  if (btnContextCompare) {
    btnContextCompare.addEventListener("click", runContextComparison);
  }
  if (contextQuery) {
    contextQuery.addEventListener("keydown", (e) => {
      if (e.key === "Enter") runContextComparison();
    });
  }
  if (viewToggle) {
    viewToggle.addEventListener("click", (event) => {
      const button = event.target.closest(".view-toggle-button");
      if (!button) return;
      activeContextView = button.dataset.view || "payload";
      viewToggle.querySelectorAll(".view-toggle-button").forEach((btn) => {
        btn.classList.toggle("view-toggle-active", btn === button);
      });
      const currentData = window._contextComparisonData;
      if (currentData) {
        renderContextComparison(currentData);
      }
    });
  }

  async function runContextComparison() {
    if (!contextQuery || !contextOutput) return;
    const query = contextQuery.value.trim();
    if (!query) {
      contextOutput.innerHTML = `<div class="empty-state"><p>Enter a query to compare context payloads.</p></div>`;
      return;
    }

    contextOutput.innerHTML = `
            <div class="empty-state">
                <div class="spinner"></div>
                <p>Requesting context comparison for '${escapeHtml(query)}'...</p>
            </div>`;

    try {
      const res = await fetch(
        `${window.CloudGraph.API_BASE}/api/v1/investigations/context-comparison`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ query, namespace: "cloudgraph-system" }),
        },
      );
      const data = await res.json();
      if (data.status === "success") {
        window._contextComparisonData = data;
        renderContextComparison(data);
      } else {
        contextOutput.innerHTML = `<div class="empty-state"><p class="log-level-error">${escapeHtml(data.detail || "Context comparison failed.")}</p></div>`;
      }
    } catch (err) {
      contextOutput.innerHTML = `<div class="empty-state"><p class="log-level-error">${escapeHtml(err.message)}</p></div>`;
    }
  }

  function renderContextComparison(data) {
    if (!contextOutput) return;

    const blocks = data.comparisons.map((item) => {
      const isAgentContext = item.config === "agent-context";
      let detailHtml = "";

      if (activeContextView === "retrieval") {
        detailHtml = `<pre class="context-payload">${escapeHtml(JSON.stringify(item.payload.retrieval || {}, null, 2))}</pre>`;
      } else if (activeContextView === "evidence") {
        const evidenceList = Array.isArray(item.payload.evidence)
          ? item.payload.evidence
              .map(
                (evidence) => `
                        <div class="context-support-item">
                            <div class="context-support-label">${escapeHtml(evidence.label || evidence.type || "Evidence")}</div>
                            <div class="context-support-detail">${escapeHtml(evidence.detail || JSON.stringify(evidence, null, 0))}</div>
                        </div>
                    `,
              )
              .join("")
          : '<div class="empty-state"><p>No evidence payload available.</p></div>';
        detailHtml = `<div class="context-support-list">${evidenceList}</div>`;
      } else if (activeContextView === "prompts") {
        if (item.payload.prompts) {
          detailHtml = `<pre class="context-payload">${escapeHtml(JSON.stringify(item.payload.prompts, null, 2))}</pre>`;
        } else {
          detailHtml = `<div class="empty-state"><p>No prompt payload available for this configuration.</p></div>`;
        }
      } else {
        detailHtml = `<pre class="context-payload">${escapeHtml(JSON.stringify(item.payload || {}, null, 2))}</pre>`;
      }

      return `
                <div class="context-card ${item.unsupported ? "context-card-unsupported" : ""}">
                    <div class="context-card-header">
                        <div class="context-card-title">${escapeHtml(item.label)}</div>
                        <span class="context-card-pill">${escapeHtml(item.config)}</span>
                    </div>
                    <div class="context-card-detail">${escapeHtml(item.detail)}</div>
                    <div class="context-card-key">${activeContextView === "payload" ? "Payload" : activeContextView === "retrieval" ? "Retrieval Config" : activeContextView === "evidence" ? "Evidence" : "Prompts"}</div>
                    ${detailHtml}
                    ${isAgentContext && activeContextView === "evidence" && item.payload.raw_logs ? `<div class="context-card-key">Raw Logs</div><pre class="context-payload">${escapeHtml(JSON.stringify(item.payload.raw_logs, null, 2))}</pre>` : ""}
                    ${isAgentContext && activeContextView === "evidence" && item.payload.raw_metrics ? `<div class="context-card-key">Raw Metrics</div><pre class="context-payload">${escapeHtml(JSON.stringify(item.payload.raw_metrics, null, 2))}</pre>` : ""}
                </div>
            `;
    });

    contextOutput.innerHTML = `
            <div class="context-explorer-summary">
                <div>Compared ${data.comparisons.length} configuration payloads for query '<strong>${escapeHtml(data.query)}</strong>'.</div>
                <div>Unsupported claim rate: <strong>${Math.round(data.unsupported_claim_rate * 100)}%</strong></div>
            </div>
            <div class="context-comparison-grid">
                ${blocks.join("")}
            </div>
        `;
  }

  // Trigger investigation on load if redirected with ?run=true
  const urlParams = new URLSearchParams(window.location.search);
  if (urlParams.get("run") === "true") {
    window.history.replaceState({}, document.title, window.location.pathname);
    runInvestigation();
  }
});
