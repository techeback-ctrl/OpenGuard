const ask = document.querySelector("#ask");
const done = document.querySelector("#done");
const result = document.querySelector("#result");
const replies = {
  accepted: "Đã gửi yêu cầu cho bố mẹ. Em có thể xem phản hồi trong Góc của em.",
  pending: "Em đã gửi yêu cầu rồi. Hãy đợi bố mẹ trả lời nhé.",
  offline: "Chưa kết nối được. Em có thể gửi lại trong Góc của em.",
  unavailable: "Chưa xác nhận được thời gian còn lại. Em hãy kiểm tra trong Góc của em."
};

ask.addEventListener("click", async () => {
  if (ask.disabled) return;
  ask.disabled = true;
  result.textContent = "Đang gửi yêu cầu…";
  try {
    const reply = await chrome.runtime.sendNativeMessage("com.openguard.kids", {op: "extra_time"});
    result.textContent = replies[reply?.status] ?? "Chưa xác nhận được yêu cầu. Em hãy kiểm tra trong Góc của em.";
  } catch {
    result.textContent = replies.unavailable;
  }
});

done.addEventListener("click", async () => {
  try {
    const tab = await chrome.tabs.getCurrent();
    if (tab?.id != null) await chrome.tabs.remove(tab.id);
  } catch {
    result.textContent = "Em có thể đóng thẻ này.";
  }
});
