// Observe a specific published revision without replacing a parent's unsaved edits.
const labels = {
  pending: "Đang đồng bộ với thiết bị…",
  offline: "Thiết bị ngoại tuyến. Chờ kết nối lại.",
  failed: "Thiết bị chưa áp dụng được chính sách. Đang thử lại.",
  unknown: "Chưa kiểm tra được trạng thái đồng bộ.",
  newer: "Đã có chính sách mới hơn. Tải lại để xem.",
  applied: "Đã áp dụng trên thiết bị"
};

function receiptText(model) {
  const time = new Date(model.ack_ms).toLocaleString("vi-VN");
  const duration = model.delay_ms === null ? "" :
    " · Đồng bộ trong " + (model.delay_ms / 1000).toLocaleString("vi-VN", {maximumFractionDigits: 2}) + " giây";
  return labels.applied + " · Xác nhận lúc " + time + duration;
}

export class PolicyDelivery {
  constructor(route, element) {
    this.route = route + "/sync";
    this.element = element;
    this.version = 0;
    this.request = null;
    this.timer = null;
    document.addEventListener("visibilitychange", () => this.watch(this.version));
  }

  watch(version) {
    clearTimeout(this.timer);
    this.request?.abort();
    this.request = null;
    this.version = version;
    this.element.hidden = !version;
    if (!version || document.hidden) return;
    this.show("pending");
    this.check();
  }

  show(state, text = labels[state]) {
    this.element.dataset.state = state;
    this.element.textContent = "Phiên bản " + this.version + " · " + text;
  }

  async check() {
    const request = this.request = new AbortController();
    const timeout = setTimeout(() => request.abort(), 6000);
    let delay = 4000;
    try {
      const response = await fetch(this.route, {credentials:"same-origin", cache:"no-store", signal:request.signal});
      if (!response.ok) throw new Error("sync unavailable");
      const model = await response.json();
      if (request !== this.request) return;
      if (!Number.isSafeInteger(model.version) || model.version < this.version) throw new Error("stale");
      if (model.version > this.version) return this.show("newer");
      if (model.state === "applied" && Number.isSafeInteger(model.ack_ms) && model.ack_ms > 0 &&
          (model.delay_ms === null || (Number.isSafeInteger(model.delay_ms) && model.delay_ms >= 0))) {
        return this.show("applied", receiptText(model));
      }
      if (!["pending", "failed", "offline"].includes(model.state)) throw new Error("invalid state");
      this.show(model.state);
      delay = model.state === "pending" ? 1000 : 3000;
    } catch {
      if (request === this.request) this.show("unknown");
    } finally {
      clearTimeout(timeout);
    }
    if (request === this.request) this.timer = setTimeout(() => this.check(), delay);
  }
}
