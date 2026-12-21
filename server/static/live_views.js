// Quiet same-origin reads. Only an explicit user action may submit a form.
const interval = 15000;
const displayed = () => navigator.onLine && !document.hidden;

export async function readHtml(response) {
  if (!response.headers.get("Content-Type")?.startsWith("text/html")) throw new Error("unexpected view");
  return new DOMParser().parseFromString(await response.text(), "text/html");
}

function replaceChanged(root, page, selector) {
  const old = root.querySelector(selector), next = page.querySelector(selector);
  if (old && next && !old.isEqualNode(next)) old.replaceWith(next);
}

function requestRows(rows, incoming) {
  const previous = new Map(Array.from(rows.children, node => [node.id, node]));
  let cursor = rows.firstElementChild;
  for (const next of Array.from(incoming.children)) {
    const item = previous.get(next.id);
    previous.delete(next.id);
    // Keep native selection, checked state and focus only for the same decision/version.
    if (item?.isEqualNode(next)) {
      if (item !== cursor) rows.insertBefore(item, cursor);
      cursor = item.nextElementSibling;
    } else if (item === cursor) {
      item.replaceWith(next);
      cursor = next.nextElementSibling;
    } else {
      item?.remove();
      rows.insertBefore(next, cursor);
    }
  }
  for (const item of previous.values()) item.remove();
}

export function updateRequests(root, page) {
  const current = root.querySelector("#request-content"), next = page.querySelector("#request-content");
  if (!next || !current || current.dataset.sessionCheck !== next.dataset.sessionCheck) {
    throw new Error("request session changed");
  }
  requestRows(current.querySelector("#request-rows"), next.querySelector("#request-rows"));
  replaceChanged(current, next, "#request-pages");
  replaceChanged(root, page, "#request-updated");
  const forms = current.querySelector("#request-forms"), fresh = next.querySelector("#request-forms");
  // Child request IDs are generated per render. Never rotate them while typing.
  const machines = forms.querySelector("[name=device_id]"), options = fresh.querySelector("[name=device_id]");
  if (!!machines !== !!options) forms.replaceWith(fresh);
  else if (machines && !machines.isEqualNode(options)) {
    for (const field of forms.querySelectorAll("[name=device_id]")) {
      const selected = field.value;
      field.replaceChildren(...options.cloneNode(true).children);
      field.value = selected;
    }
  }
}

export function updateAudit(root, page) {
  const current = root.querySelector("#audit-content"), next = page.querySelector("#audit-content");
  if (!current || !next) throw new Error("missing history");
  current.dataset.expiryMs = next.dataset.expiryMs;
  replaceChanged(root, page, "#history-device");
  replaceChanged(root, page, "#audit-notice");
  const versions = current.querySelector("[data-policy-versions]");
  if (versions) {
    const fresh = next.querySelector("[data-policy-versions]");
    const hashes = node => Array.from(node.querySelectorAll("a"), link => link.hash).join("|");
    if (fresh && hashes(versions) === hashes(fresh)) {
      for (const article of next.querySelectorAll("[data-policy-version]")) {
        const old = current.querySelector("#" + article.id);
        article.hidden = old.hidden;
        if (!old.isEqualNode(article)) old.replaceWith(article);
      }
      replaceChanged(current, next, ".version-picker .toolbar");
      return;
    }
  } else {
    // Expanded old/new values are local reading state.
    const details = current.querySelectorAll("details");
    next.querySelectorAll("details").forEach((item, index) => {
      if (details[index]?.textContent === item.textContent) item.open = details[index].open;
    });
  }
  if (!current.isEqualNode(next)) current.replaceChildren(...next.children);
}

export function updateReport(panel, incoming) {
  const report = panel.querySelector("#report-content"), next = incoming.querySelector("#report-content");
  if (!report || !next) throw new Error("missing report");
  for (const selector of [".metrics", ".web-table", "#apps", ".panel:has(meter)", ".retention"]) {
    const old = report.querySelector(selector), fresh = next.querySelector(selector);
    if (selector === "#apps" && fresh) fresh.hidden = old.hidden;
    replaceChanged(report, next, selector);
  }
  replaceChanged(panel, incoming, "#notice");
  const form = panel.querySelector("#delete-form"), replacement = incoming.querySelector("#delete-form");
  if (!!form !== !!replacement) throw new Error("report scope changed");
  if (form) {
    const matching = ["csrf","expected_generation"].every(key=>form.elements[key].value === replacement.elements[key].value);
    if (!matching || form.action !== replacement.action) form.closest(".danger").replaceWith(replacement.closest(".danger"));
    else syncReceipt(panel, incoming, form);
  }
}

function syncReceipt(panel, incoming, form) {
  const receipt = form.previousElementSibling;
  const next = incoming.querySelector("#delete-form").previousElementSibling;
  if (!receipt.isEqualNode(next)) receipt.replaceWith(next);
}

// Read ahead of the server's cutoff. A stalled read must not extend visibility.
export function polling(refresh, expire, reading) {
  let timer, cutoff;
  function cancel() {
    clearTimeout(timer);
    clearTimeout(cutoff);
  }
  function retry(delay = interval) {
    cancel();
    timer = setTimeout(refresh, delay);
  }
  function schedule(limit) {
    cancel();
    // Avoid overflowing a browser timeout for a report retained for up to 90 days.
    if (Number.isFinite(limit) && limit <= 2 ** 31 - 1) {
      cutoff = setTimeout(() => {
        expire("Đang xác minh dữ liệu hiện hành…");
        if (!reading()) retry(1000);
      }, Math.max(0, limit));
    }
    if (limit == null || limit >= interval) timer = setTimeout(refresh, limit === interval ? interval - 2000 : interval);
  }
  return {schedule, cancel, retry};
}

function observePage(suspend, refresh) {
  window.addEventListener("offline", suspend);
  window.addEventListener("pagehide", suspend);
  window.addEventListener("online", refresh);
  window.addEventListener("pageshow", event => { if (event.persisted) refresh(); });
  document.addEventListener("visibilitychange", () => document.hidden ? suspend() : refresh());
}

export function watchPage({path, apply, clear, expiry, busy = () => false}) {
  let controller;
  const poll = polling(refresh, clear, () => !!controller);
  function stop() {
    poll.cancel();
    controller?.abort();
    controller = null;
  }
  async function refresh() {
    if (!displayed() || controller || busy()) return;
    const attempt = new AbortController();
    controller = attempt;
    const deadline = setTimeout(() => attempt.abort(), 10000);
    try {
      const response = await fetch(path, {signal:attempt.signal, credentials:"same-origin",
        mode:"same-origin", cache:"no-store", redirect:"error"});
      if (!response.ok) throw new Error("view unavailable");
      const page = await readHtml(response);
      if (controller !== attempt || !displayed() || busy()) return;
      apply(page);
      poll.schedule(expiry?.());
    } catch {
      if (controller !== attempt || busy()) return;
      clear("Chưa xác minh được dữ liệu. Đang chờ kết nối lại.");
      poll.retry();
    } finally {
      clearTimeout(deadline);
      if (controller === attempt) controller = null;
    }
  }
  function suspend() {
    stop();
    clear("Nội dung đã tạm ẩn.");
  }
  observePage(suspend, refresh);
  if (displayed()) poll.schedule(expiry?.());
  else suspend();
  return stop;
}
