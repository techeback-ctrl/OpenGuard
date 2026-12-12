"use strict";
(() => {
  const content=document.getElementById("audit-content"), notice=document.getElementById("audit-notice");
  if(!content||!notice)return;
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
