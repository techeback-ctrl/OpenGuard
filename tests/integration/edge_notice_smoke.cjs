// Disposable Edge profile. Actual navigation events and rendering, synthetic native replies.
const assert = require("node:assert/strict");
const {test} = require("node:test");
const path = require("node:path");
const {chromium} = require("playwright");

async function fixture() {
  const root = path.resolve(__dirname, "../../browser/edge");
  return chromium.launchPersistentContext("", {
    executablePath: process.env.EDGE_EXE || "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    headless: true, chromiumSandbox: true,
    args: ["--headless=new", "--disable-background-networking", "--no-first-run",
      "--host-resolver-rules=MAP * ~NOTFOUND", "--disable-extensions-except=" + root,
      "--load-extension=" + root]
  });
}

async function checkLayout(page) {
  for (const [width, height] of [[1536,946], [1366,660], [1024,578], [390,844]]) {
    await page.setViewportSize({width, height});
    const fit = await page.evaluate(() => document.body.scrollWidth <= innerWidth &&
      document.querySelector("img").naturalWidth > 0 &&
      document.querySelector("#done").getBoundingClientRect().bottom <= innerHeight);
    assert.ok(fit, width + " × " + height);
  }
}

test("Edge DNS error to quota page, explicit request and dismissal", async (t) => {
  const context = await fixture();
  t.after(() => context.close());
  const worker = context.serviceWorkers()[0] || await context.waitForEvent("serviceworker", {timeout: 8000});
  await worker.evaluate(() => {
    globalThis.checks = [];
    chrome.runtime.sendNativeMessage = async (_, data) => {
      checks.push(data);
      return {status: "quota"};
    };
  });
  const page = await context.newPage();
  const url = "chrome-extension://cmamjkpkhhicikcmjfkbnmodlplgfnce/blocked.html";
  await page.goto("https://synthetic-denied.invalid/").catch(() => {});
  await page.waitForURL(url, {timeout: 8000});
  assert.deepEqual(await worker.evaluate(() => checks), [{op:"check"}]);
  await checkLayout(page);
  await page.evaluate(() => {
    globalThis.sent = [];
    chrome.runtime.sendNativeMessage = async (_, data) => {
      sent.push(data);
      return {status: "accepted"};
    };
  });
  await page.locator("#ask").click();
  assert.deepEqual(await page.evaluate(() => sent), [{op:"extra_time"}]);
  assert.match(await page.locator("#result").textContent(), /Đã gửi/);
  assert.ok(await page.locator("#ask").isDisabled());
  const closed = page.waitForEvent("close");
  await page.locator("#done").click();
  await closed;
});
