const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const dir = path.resolve(__dirname, "../../browser/edge");
const read = name => fs.readFileSync(path.join(dir,name),"utf8");

function setup(status="quota") {
  const events = {}, sent = [], opened = [];
  const listen = name => ({addListener(callback) { events[name]=callback; }});
  const chrome = {
    webNavigation: {onErrorOccurred:listen("error"),onBeforeNavigate:listen("new"),onCommitted:listen("commit")},
    runtime: {getURL: name => "ext/" + name, sendNativeMessage: async (host,data) => {
      sent.push(data);
      return {status};
    }},
    tabs: {get: async () => ({active:true}), update: async (id,data) => opened.push([id,data.url]),
           onRemoved:listen("close")}
  };
  vm.runInNewContext(read("worker.js"),{chrome, setTimeout, clearTimeout});
  return {events, sent, opened};
}
const error = {tabId:9,frameId:0,error:"net::ERR_NAME_NOT_RESOLVED"};
const settle = () => new Promise(resolve=>setImmediate(resolve));

test("only a confirmed top frame DNS error changes the existing tab",async () => {
  const {events,sent,opened}=setup();
  events.error({...error,frameId:1});
  events.error({...error,error:"net::ERR_INTERNET_DISCONNECTED"});
  events.error({...error, get url() {throw Error("must not inspect URL");}});
  await settle();
  assert.equal(JSON.stringify(sent),'[{"op":"check"}]');
  assert.deepEqual(opened,[[9,"ext/blocked.html"]]);
});
test("no redirect for stale replies, closed tab or unconfirmed quota",async () => {
  for(const action of ["new","close","commit","unavailable"]) {
    const {events,opened}=setup(action==="unavailable" ? action : "quota");
    events.error(error);
    if(action!=="unavailable") events[action](action==="close"?9:error);
    await settle();
    assert.equal(opened.length,0);
  }
});
test("extension ID is bound to the bridge and no history or site access is requested",()=>{
  const manifest=JSON.parse(read("manifest.json"));
  const id=require("node:crypto").createHash("sha256").update(Buffer.from(manifest.key,"base64"))
    .digest("hex").slice(0,32).replace(/./g,c=>String.fromCharCode(97+parseInt(c,16)));
  assert.equal(id,"cmamjkpkhhicikcmjfkbnmodlplgfnce");
  assert.deepEqual(manifest.permissions.sort(),["nativeMessaging","webNavigation"]);
  assert.equal(manifest.host_permissions,undefined);
});
