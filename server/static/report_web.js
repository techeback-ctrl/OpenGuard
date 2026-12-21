"use strict";
{
  const report = document.querySelector("[data-report-view]");
  let filter = "all";
  let section = location.hash === "#apps" ? "apps" : "web";

  function applySection() {
    const buttons = report.querySelectorAll("[data-section]");
    for (const button of buttons) {
      const name = button.dataset.section;
      button.setAttribute("aria-pressed", String(name === section));
      report.querySelector("#" + name).hidden = name !== section;
    }
  }

  function applyFilter() {
    const rows = Array.from(report.querySelectorAll("[data-web-row]"));
    for (const row of rows) row.hidden = filter !== "all" && Number(row.dataset[filter]) === 0;
    report.querySelectorAll("[data-web-filter]").forEach(button => {
      button.setAttribute("aria-pressed", String(button.dataset.webFilter === filter));
    });
    const empty = report.querySelector("[data-web-empty]");
    if (empty) empty.hidden = rows.some(row => !row.hidden);
  }

  report?.addEventListener("click", event => {
    const tab = event.target.closest("[data-section]");
    if (tab) {
      section = tab.dataset.section;
      applySection();
    }
    const button = event.target.closest("[data-web-filter]");
    if (!button) return;
    filter = button.dataset.webFilter;
    applyFilter();
  });
  report?.addEventListener("report-loaded", () => { applySection(); applyFilter(); });
  if (report) applySection();
  document.querySelector("[data-report-scope]")?.addEventListener("change", event => {
    if (!event.target.matches("[data-report-device]")) return;
    location.assign(event.target.value + (location.pathname.endsWith("/week") ? "week" : "day"));
  });
}
