const route = "/parent/requests/notifications";
const kinds = {extra_time: "Xin thêm giờ", mistaken_block: "Báo chặn nhầm"};
const statuses = {pending: "Đang chờ phản hồi", granted: "Đã chấp thuận", denied: "Đã từ chối"};
const dates = new Intl.DateTimeFormat("vi-VN", {
  timeZone: "Asia/Ho_Chi_Minh", dateStyle: "short", timeStyle: "short"
});

function itemRow(item, root) {
  const row = document.createElement("li");
  const label = document.createElement("a");
  const path = location.pathname === "/ui/parent/requests" ? "/ui/parent/requests/page/1" : "/ui/parent/requests";
  label.href = path + "#request-" + encodeURIComponent(item.request_id);
  label.textContent = kinds[item.kind] + (item.status === "pending" ? " · Xem và xử lý" : " · Xem phản hồi");
  const child = Array.from(root.querySelectorAll("[data-dashboard-child]"))
    .find(profile => profile.dataset.dashboardChild === item.child_id);
  const detail = document.createElement("small");
  const profile = child?.querySelector("h2")?.textContent;
  detail.textContent = [profile, dates.format(item.requested_at / 1000), statuses[item.status]].filter(Boolean).join(" · ");
  row.append(label, detail);
  return row;
}

class RequestNotices {
  constructor(bell, root, online, denied) {
    this.bell = bell;
    this.root = root;
    this.online = online;
    this.denied = denied;
    this.trigger = bell.querySelector("summary");
    this.badge = document.getElementById("unread-requests");
    this.status = document.getElementById("notification-status");
    this.list = document.getElementById("notification-list");
    this.controller = null;
    this.markOnLoad = false;
    this.timer = null;
    this.count = null;
    bell.addEventListener("toggle", () => this.toggle());
    bell.addEventListener("keydown", event => {
      if (event.key === "Escape" && bell.open) {
        bell.open = false;
        this.trigger.focus();
      }
    });
    document.addEventListener("click", event => {
      if (bell.open && !bell.contains(event.target)) bell.open = false;
    });
  }

  toggle() {
    if (this.bell.open && this.online()) {
      this.markOnLoad = true;
      this.message("Đang tải thông báo…");
      if (this.waiting) {
        this.controller?.abort();
        this.controller = null;
      }
      this.refresh();
    } else {
      this.markOnLoad = false;
      this.list.replaceChildren();
    }
  }

  message(text) {
    this.status.textContent = text;
    this.status.hidden = !text;
  }

  setCount(count) {
    this.count = count;
    this.badge.textContent = count ? String(count) : "";
    this.badge.hidden = count === 0;
    const badge = document.getElementById("queue-badge");
    if (badge) {
      badge.hidden = !count;
      badge.textContent = count ? String(count) : "";
      badge.setAttribute("aria-label", count + " chưa đọc");
    }
    this.trigger.setAttribute("aria-label",
      count ? "Thông báo, " + count + " yêu cầu chưa đọc" : "Thông báo yêu cầu của trẻ");
  }

  show(data) {
    this.setCount(data.unread_count);
    if (!this.bell.open) return;
    const scroll = this.list.scrollTop;
    const items = data.items.map(item => itemRow(item, this.root));
    if (items.length !== this.list.children.length || items.some((item,i) => !item.isEqualNode(this.list.children[i]))) {
      this.list.replaceChildren(...items);
    }
    this.list.scrollTop = scroll;
    this.message(data.items.length ? "" : "Chưa có yêu cầu của trẻ.");
  }

  async read(attempt, ids, wait = false) {
    const options = {
      mode: "same-origin", credentials: "same-origin", cache: "no-store", signal: attempt.signal,
      headers: {"X-CSRF-Token": this.root.dataset.csrf}
    };
    if (wait) options.headers["X-Wait-Unread"] = String(this.count);
    if (ids) {
      options.method = "POST";
      options.headers["Content-Type"] = "application/json";
      options.body = JSON.stringify({request_ids: ids});
      options.referrerPolicy = "strict-origin";
    }
    const response = await fetch(ids ? route + "/seen" : route, options);
    if (!attempt.signal.aborted && (response.status === 401 || response.status === 403)) this.denied();
    if (!response.ok) throw new Error("notifications unavailable");
    return response.json();
  }

  async refresh(wait = false) {
    if (!this.online() || this.controller) return;
    clearTimeout(this.timer);
    const attempt = new AbortController();
    this.controller = attempt;
    this.waiting = wait;
    let delay = 200;
    const deadline = setTimeout(() => attempt.abort(), 18000);
    try {
      const data = await this.read(attempt, null, wait);
      if (this.controller !== attempt || !this.online()) return;
      this.show(data);
      if (this.bell.open && this.markOnLoad) {
        this.markOnLoad = false;
        const ids = data.items.filter(item => item.unread).map(item => item.request_id);
        if (ids.length) {
          const seen = await this.read(attempt, ids);
          if (this.controller === attempt && this.online()) this.setCount(seen.unread_count);
        }
      }
    } catch {
      delay = 3000;
      if (this.controller === attempt) {
        this.setCount(0);
        this.count = null;
        this.list.replaceChildren();
        if (this.bell.open) this.message("Chưa cập nhật được thông báo.");
      }
    } finally {
      clearTimeout(deadline);
      if (this.controller === attempt) {
        this.controller = null;
        this.waiting = false;
        if (this.online()) this.timer = setTimeout(() => this.refresh(this.count !== null), delay);
      }
    }
  }

  stop() {
    clearTimeout(this.timer);
    if (this.controller) this.controller.abort();
    this.controller = null;
    this.markOnLoad = false;
    this.bell.open = false;
    this.bell.hidden = true;
    this.list.replaceChildren();
    this.setCount(0);
    this.message("");
  }

  start() {
    this.bell.hidden = false;
    this.refresh();
  }
}

export function requestNotices(root, online, denied) {
  const bell = document.getElementById("request-notifications");
  return bell ? new RequestNotices(bell, root, online, denied) : {start() {}, refresh() {}, stop() {}};
}

export function pageNotices(root) {
  if (!root || !document.getElementById("request-notifications")) return;
  const online = () => !document.hidden && navigator.onLine;
  const notices = requestNotices(root, online, () => notices.stop());
  const update = () => online() ? notices.start() : notices.stop();
  document.addEventListener("visibilitychange", update);
  window.addEventListener("online", update);
  window.addEventListener("offline", update);
  window.addEventListener("pagehide", () => notices.stop());
  window.addEventListener("pageshow", update);
  update();
}
