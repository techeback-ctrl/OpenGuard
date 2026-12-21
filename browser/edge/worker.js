// Browser-only presentation. Never inspect a navigation URL or inject into a site.
const host = "com.openguard.kids";
const pending = new Map();

function invalidate({tabId, frameId}) {
  if (frameId === 0) pending.delete(tabId);
}

async function explain({tabId, frameId, error}) {
  if (frameId !== 0 || tabId < 0) return;
  pending.delete(tabId);
  if (error !== "net::ERR_NAME_NOT_RESOLVED" && error !== "net::ERR_NAME_RESOLUTION_FAILED") return;
  const token = {};
  pending.set(tabId, token);
  const timeout = setTimeout(() => {
    if (pending.get(tabId) === token) pending.delete(tabId);
  }, 3500);
  try {
    const tab = await chrome.tabs.get(tabId);
    if (!tab.active || tab.incognito || pending.get(tabId) !== token) return;
    const reply = await chrome.runtime.sendNativeMessage(host, {op: "check"});
    if (reply?.status !== "quota" || pending.get(tabId) !== token) return;
    const current = await chrome.tabs.get(tabId);
    if (current.active && !current.incognito && pending.get(tabId) === token) {
      await chrome.tabs.update(tabId, {url: chrome.runtime.getURL("blocked.html")});
    }
  } catch {
    // Leave the original browser error alone when the tab or bridge is unavailable.
  } finally {
    clearTimeout(timeout);
    if (pending.get(tabId) === token) pending.delete(tabId);
  }
}

chrome.webNavigation.onBeforeNavigate.addListener(invalidate);
chrome.webNavigation.onCommitted.addListener(invalidate);
chrome.tabs.onRemoved.addListener(tabId => pending.delete(tabId));
chrome.webNavigation.onErrorOccurred.addListener(explain, {url: [{schemes: ["http", "https"]}]});
