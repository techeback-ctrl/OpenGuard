const route = "/parent/requests/notifications";
const kinds = {extra_time: "Xin thêm 15 phút", mistaken_block: "Báo chặn nhầm"};
const statuses = {pending: "Đang chờ phản hồi", granted: "Đã chấp thuận", denied: "Đã từ chối"};
const dates = new Intl.DateTimeFormat("vi-VN", {
  timeZone: "Asia/Ho_Chi_Minh", dateStyle: "short", timeStyle: "short"
});

function itemRow(item, root) {
  const row = document.createElement("li");
  const label = document.createElement("strong");
  label.textContent = kinds[item.kind];
  const child = Array.from(root.querySelectorAll("[data-dashboard-child]"))
    .find(profile => profile.dataset.dashboardChild === item.child_id);
  const detail = document.createElement("small");
  const profile = child?.querySelector("h2").textContent || "Hồ sơ " + item.child_id;
  detail.textContent = [profile, dates.format(item.requested_at / 1000), statuses[item.status]].join(" · ");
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
    this.badge.textContent = count ? String(count) : "";
    this.badge.hidden = count === 0;
    this.trigger.setAttribute("aria-label",
      count ? "Thông báo, " + count + " yêu cầu chưa đọc" : "Thông báo yêu cầu của trẻ");
  }

  show(data) {
    this.setCount(data.unread_count);
    if (!this.bell.open) return;
    const scroll = this.list.scrollTop;
    this.list.replaceChildren(...data.items.map(item => itemRow(item, this.root)));
    this.list.scrollTop = scroll;
    this.message(data.items.length ? "" : "Chưa có yêu cầu của trẻ.");
  }

  async read(attempt, ids) {
    const options = {
      mode: "same-origin", credentials: "same-origin", cache: "no-store", signal: attempt.signal,
      headers: {"X-CSRF-Token": this.root.dataset.csrf}
    };
    if (ids) {
      options.method = "POST";
      options.headers["Content-Type"] = "application/json";
      options.body = JSON.stringify({request_ids: ids});
      options.referrerPolicy = "strict-origin";
    }
    const response = await fetch(ids ? route + "/seen" : route, options);
    if (response.status === 401 || response.status === 403) this.denied();
    if (!response.ok) throw new Error("notifications unavailable");
    return response.json();
  }

  async refresh() {
    if (!this.online() || this.controller) return;
    const attempt = new AbortController();
    this.controller = attempt;
    try {
      const data = await this.read(attempt);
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
      if (this.controller === attempt) {
        this.setCount(0);
        this.list.replaceChildren();
        if (this.bell.open) this.message("Chưa cập nhật được thông báo.");
      }
    } finally {
      if (this.controller === attempt) this.controller = null;
    }
  }

  stop() {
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
