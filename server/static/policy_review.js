const byId = id => document.getElementById(id);

export function selectPanel() {
  const week = location.hash === "#schedule";
  byId("settings-panel").hidden = week;
  byId("schedule-panel").hidden = !week;
  for (const link of document.querySelectorAll('.workspace-tabs a[href^="#"]')) {
    if ((link.hash === "#schedule") === week) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
}

export function configurePanels(form) {
  selectPanel();
  window.addEventListener("hashchange", selectPanel);
  form.addEventListener("invalid", () => {
    if (byId("settings-panel").hidden) {
      history.replaceState(null, "", "#setup");
      selectPanel();
    }
  }, true);
  for (const link of document.querySelectorAll('#policy-editor a[href^="#"]')) {
    link.addEventListener("click", event => {
      event.preventDefault();
      history.replaceState(null, "", link.hash);
      selectPanel();
      window.scrollTo(0, 0);
    });
  }
}

function comparison(model) {
  byId("diff-old").textContent = model.base ? "Trước · v" + model.base : "Trước";
  byId("diff-new").textContent = "Sau · v" + (model.base + 1);
  byId("draft-diff").replaceChildren(...model.changes.map(change => {
    const row = document.createElement("tr");
    change.forEach((text, index) => {
      const cell = document.createElement(index ? "td" : "th");
      if (index === 0) cell.scope = "row";
      cell.textContent = text;
      row.append(cell);
    });
    return row;
  }));
}

export function reviewDialog(publish) {
  const dialog = byId("policy-review"), confirm = byId("confirm-form");
  let reviewed;
  function reset() {
    reviewed = null;
    confirm.reset();
    byId("draft-diff").replaceChildren();
  }
  dialog.addEventListener("close", () => { if (!dialog.open) reset(); });
  byId("cancel-review").addEventListener("click", () => dialog.close());
  confirm.addEventListener("submit", event => {
    event.preventDefault();
    if (!reviewed || !dialog.open || !byId("confirm-policy").checked) return;
    const body = reviewed;
    dialog.close();
    reset();
    publish(body);
  });
  return {
    show(model, body) {
      reviewed = body;
      comparison(model);
      byId("confirm-policy").checked = false;
      dialog.showModal();
      dialog.scrollTop = 0;
    },
    clear() {
      if (dialog.open) dialog.close();
      reset();
    }
  };
}
