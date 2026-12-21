"use strict";
(() => {
  const content=document.getElementById("audit-content"), notice=document.getElementById("audit-notice");
  if(!content||!notice)return;
  const versions = content.querySelector("[data-policy-versions]");
  if (versions?.firstElementChild) {
    const selectVersion = () => {
      const links = Array.from(versions.querySelectorAll("a"));
      const selected = links.find(link => link.hash === location.hash) || links[0];
      for (const link of links) {
        const active = link === selected;
        if (active) link.setAttribute("aria-current", "true");
        else link.removeAttribute("aria-current");
        const entry = document.getElementById(link.hash.slice(1));
        if (entry) entry.hidden = !active;
      }
    };
    versions.addEventListener("click", event => {
      const link = event.target.closest("a");
      if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      history.replaceState(null, "", link.hash);
      selectVersion();
    });
    selectVersion();
  }
  let hidden=false;
  function clear(message){hidden=true;content.replaceChildren();content.hidden=true;notice.textContent=message;}
  function refresh(){if(!document.hidden&&navigator.onLine)location.reload();}
  window.addEventListener("pagehide",()=>clear("Trang đã đóng."));
  window.addEventListener("pageshow",event=>{if(event.persisted)refresh();});
  window.addEventListener("offline",()=>clear("Mất kết nối. Không hiển thị lịch sử cũ."));
  window.addEventListener("online",refresh);
  document.addEventListener("visibilitychange",()=>{if(document.hidden)clear("Lịch sử đã tạm ẩn.");else if(hidden)refresh();});
  window.setTimeout(()=>{clear("Đang xác minh lịch sử hiện hành.");window.setTimeout(refresh,1000);},Number(content.dataset.expiryMs));
})();
