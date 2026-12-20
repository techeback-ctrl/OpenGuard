const errors = {
  403: "Phiên đăng nhập hoặc quyền quản lý đã thay đổi.",
  409: "Chưa xác minh được ứng dụng. Hãy lấy lại danh sách.",
  504: "Máy Windows chưa phản hồi. Hãy mở khóa máy và kiểm tra kết nối cùng biểu tượng OpenGuard."
};
const listLifetimeMs = 110000;

export class ApplicationPicker {
  constructor(root, route, add) {
    this.root = root;
    this.route = route;
    this.add = add;
    this.loadButton = document.getElementById("load-apps");
    this.chooseButton = document.getElementById("choose-app");
    this.panel = document.getElementById("app-picker");
    this.select = document.getElementById("device-apps");
    this.status = document.getElementById("app-picker-status");
    this.pending = null;
    this.expiry = null;
    this.loadButton.addEventListener("click", () => this.load());
    this.chooseButton.addEventListener("click", () => this.choose());
    this.select.addEventListener("change", () => this.controls());
  }

  controls() {
    this.loadButton.disabled = this.pending !== null;
    this.chooseButton.disabled = this.pending !== null || !this.select.value;
  }

  message(text) {
    this.status.textContent = text;
  }

  clear() {
    clearTimeout(this.expiry);
    this.expiry = null;
    this.pending?.abort();
    this.pending = null;
    this.select.replaceChildren();
    this.panel.hidden = true;
    this.message("");
    this.controls();
  }

  async request(data, update) {
    if (this.pending) return;
    const attempt = new AbortController();
    const deadline = setTimeout(() => attempt.abort(), 22000);
    this.pending = attempt;
    this.controls();
    try {
      const response = await fetch(this.route, {
        method: "POST", mode: "same-origin", credentials: "same-origin", cache: "no-store",
        referrerPolicy: "strict-origin", signal: attempt.signal,
        headers: {"Content-Type": "application/json", "X-CSRF-Token": this.root.dataset.csrf},
        body: JSON.stringify(data)
      });
      if (!response.ok) {
        if (this.pending === attempt) this.message(errors[response.status] || "Chưa nhận được danh sách ứng dụng.");
        return;
      }
      const result = await response.json();
      if (this.pending === attempt && !document.hidden) update(result);
    } catch {
      if (this.pending === attempt) this.message("Chưa xác minh được kết quả. Hãy thử lấy lại danh sách.");
    } finally {
      clearTimeout(deadline);
      if (this.pending === attempt) {
        this.pending = null;
        this.controls();
      }
    }
  }

  load() {
    this.clear();
    this.message("Đang lấy danh sách ứng dụng…");
    this.request({}, result => this.showApplications(result.apps));
  }

  showApplications(apps) {
    const options = apps.map(app => new Option(app.label, app.id));
    this.select.replaceChildren(new Option("Chọn ứng dụng", ""), ...options);
    this.panel.hidden = options.length === 0;
    this.message(options.length ? "" : "Chưa tìm thấy ứng dụng có thể chọn trong menu Start.");
    if (options.length) {
      this.expiry = setTimeout(() => {
        this.clear();
        this.message("Danh sách đã hết hạn. Hãy lấy lại để tiếp tục chọn.");
      }, listLifetimeMs);
    }
  }

  choose() {
    const choice = this.select.selectedOptions[0];
    if (!choice?.value || this.pending) return;
    this.message("Đang xác minh ứng dụng…");
    this.request({choice_id: choice.value}, result => {
      this.message(this.add(result.app, choice.textContent));
    });
  }
}
