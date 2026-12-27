/**
 * CloudGraph study results.
 * Shows results.json, which publish_results.py writes from the finished study. Without
 * that file there is no result yet, and the page says so. It never starts a run.
 */
document.addEventListener("DOMContentLoaded", () => {
  const output = document.getElementById("study-results");
  const escapeHtml = window.CloudGraph.escapeHtml;

  const METHODS = {
    none: "Agents, no evidence",
    raw: "Agents, all evidence",
    search: "Agents, search",
    hybrid: "Agents, search and graph",
    single: "One LLM, search and graph",
  };
  const percent = (share) => `${Math.round(share * 100)}%`;
  const points = (share) =>
    `${share > 0 ? "+" : ""}${(share * 100).toFixed(1)}`;

  function table(head, rows) {
    const cells = (tag, row) =>
      row.map((cell) => `<${tag}>${cell}</${tag}>`).join("");
    return `
      <div class="results-table-frame">
        <table class="results-table">
          <thead><tr>${cells("th", head.map(escapeHtml))}</tr></thead>
          <tbody>${rows.map((row) => `<tr>${cells("td", row)}</tr>`).join("")}</tbody>
        </table>
      </div>`;
  }

  function show(study) {
    const methods = Object.entries(study.methods).map(([name, result]) => [
      escapeHtml(METHODS[name] || name),
      percent(result.right_service),
      percent(result.right_fault_type),
      percent(result.path_correct),
      escapeHtml(result.calls_per_incident),
      `$${result.cost_per_incident.toFixed(4)}`,
    ]);
    const rules = Object.entries(study.simple_rules).map(([name, share]) => [
      `No LLM: ${escapeHtml(name)}`,
      percent(share),
      "",
      "",
      "0",
      "$0",
    ]);
    const comparisons = Object.entries(study.comparisons).map(
      ([name, result]) => [
        escapeHtml(name),
        points(result.difference),
        result.interval_95.map(points).join(" to "),
      ],
    );
    const names = Object.keys(study.methods);
    const incidents = study.incidents.map((incident) => [
      `<a href="${escapeHtml(study.traces + incident.id)}.md">${escapeHtml(incident.id)}</a>`,
      escapeHtml(incident.system),
      escapeHtml(incident.faults),
      ...names.map((name) => percent(incident.right_service[name])),
    ]);
    output.innerHTML = `
      <p class="results-text">
        ${escapeHtml(study.incidents.length)} incidents, each diagnosed three times
        with every method by ${escapeHtml(study.model)}. "Right service" is the share
        of the diagnoses that named the true cause from the dataset.
      </p>
      ${table(["Method", "Right service", "And right fault", "Right path steps", "LLM calls", "Cost"], [...methods, ...rules])}
      <h3>Planned comparisons, in percentage points</h3>
      ${table(["Comparison", "Difference", "95% interval"], comparisons)}
      <h3>Every incident, with a link to its full trace</h3>
      ${table(["Incident", "System", "Fault", ...names], incidents)}`;
  }

  async function load() {
    try {
      const reply = await fetch("results.json");
      if (reply.status === 404) {
        output.innerHTML = `
          <div class="empty-state">
            <p>The final study of 100 incidents has not been run yet.</p>
            <p>Its results will be shown here. No numbers are shown before that.</p>
          </div>`;
        return;
      }
      if (!reply.ok) throw new Error(`the server answered ${reply.status}`);
      show(await reply.json());
    } catch (err) {
      output.innerHTML = `<div class="empty-state"><p class="log-level-error">The results could not be read: ${escapeHtml(err.message)}</p></div>`;
    }
  }
  load();
});
