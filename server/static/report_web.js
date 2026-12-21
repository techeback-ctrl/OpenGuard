"use strict";
{
  const report = document.querySelector("[data-report-view]");
  let filter = "all", sort = "newest", page = 0, topTen = false;
  const pageSize = 20;
  let section = location.hash === "#apps" ? "apps" : "web";

  function applySection() {
    const buttons = report.querySelectorAll("[data-section]");
    for (const button of buttons) {
      const name = button.dataset.section;
      button.setAttribute("aria-pressed", String(name === section));
      report.querySelector("#" + name).hidden = name !== section;
    }
  }

  function compare(a, b) {
    const order = topTen ? "most" : sort;
    const diff = order === "most" ? b.count - a.count : order === "fewest" ? a.count - b.count
      : order === "oldest" ? a.seen - b.seen : b.seen - a.seen;
    return diff || (a.name < b.name ? -1 : a.name > b.name ? 1 : 0);
  }

  function describe(row) {
    const count = filter === "all" ? Number(row.dataset.allowed) + Number(row.dataset.blocked)
      : Number(row.dataset[filter]);
    return {row, count, name: row.querySelector("bdi").textContent, seen: Number(row.dataset.seen)};
  }

  function applyFilter() {
    const web = report.querySelector("#web");
    const body = web?.querySelector(".web-table tbody");
    if (!body) return;
    const rows = Array.from(body.rows, describe);
    const matches = rows.filter(item => item.count > 0).sort(compare);
    const total = matches.length;
    page = topTen ? 0 : Math.min(page, Math.max(0, Math.ceil(total / pageSize) - 1));
    const first = page * pageSize;
    const last = Math.min(first + (topTen ? 10 : pageSize), total);
    const visible = matches.slice(first, last).map(item => item.row);
    const selected = new Set(visible);
    for (const {row} of rows) row.hidden = !selected.has(row);
    body.prepend(...visible);
    web.querySelectorAll("[data-web-filter]").forEach(button => {
      button.setAttribute("aria-pressed", String(button.dataset.webFilter === filter));
    });
    const select = web.querySelector("[data-web-sort]");
    select.disabled = topTen;
    select.value = topTen ? "most" : sort;
    web.querySelector("[data-web-top]").setAttribute("aria-pressed", String(topTen));
    web.querySelector("[data-web-empty]").hidden = total > 0;
    web.querySelector("[data-web-pages]").hidden = topTen || total <= pageSize;
    web.querySelector("[data-web-prev]").disabled = page === 0;
    web.querySelector("[data-web-next]").disabled = last >= total;
    web.querySelector("[data-web-range]").textContent = total ?
      `${first + 1}–${last} / ${total} tên miền` : "";
  }

  report?.addEventListener("change", event => {
    if (!event.target.matches("[data-web-sort]")) return;
    sort = event.target.value;
    page = 0;
    applyFilter();
  });

  report?.addEventListener("click", event => {
    const tab = event.target.closest("[data-section]");
    if (tab) {
      section = tab.dataset.section;
      applySection();
    }
    const button = event.target.closest("[data-web-filter]");
    if (button) {
      filter = button.dataset.webFilter;
      page = 0;
    } else if (event.target.closest("[data-web-top]")) {
      topTen = !topTen;
      page = 0;
    } else if (event.target.closest("[data-web-prev]")) page = Math.max(0, page - 1);
    else if (event.target.closest("[data-web-next]")) page++;
    else return;
    applyFilter();
  });
  report?.addEventListener("report-loaded", () => { applySection(); applyFilter(); });
  if (report) { applySection(); applyFilter(); }
  document.querySelector("[data-report-scope]")?.addEventListener("change", event => {
    if (!event.target.matches("[data-report-device]")) return;
    location.assign(event.target.value + (location.pathname.endsWith("/week") ? "week" : "day"));
  });
}
