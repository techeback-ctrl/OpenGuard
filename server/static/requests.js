"use strict";
(() => {
  const root=document.getElementById("request-content");
  const notice=document.getElementById("request-notice");
  if(!root||!notice)return;
  let submitting=false;
  function suspend(message){
    root.hidden=true;root.replaceChildren();notice.textContent=message;
  }
  root.querySelectorAll("form").forEach(form=>form.addEventListener("submit",event=>{
    if(submitting){event.preventDefault();return;}
    submitting=true;
    // Native form submission preserves the server-generated request ID.
    root.querySelectorAll("button").forEach(button=>button.disabled=true);
    notice.textContent="Đang gửi. Không tạo yêu cầu mới trước khi xác minh kết quả.";
  }));
  window.addEventListener("offline",()=>suspend("Mất kết nối. Hãy tải lại khi có mạng; không tự gửi lại."));
  window.addEventListener("online",()=>location.reload());
  window.addEventListener("pagehide",()=>suspend("Trang yêu cầu đã đóng."));
  window.addEventListener("pageshow",event=>{if(event.persisted)location.reload();});
})();
