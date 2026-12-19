"use strict";
(() => {
  const byId=id=>document.getElementById(id);
  const token=byId("nt6-token"), hosts=byId("nt6-hosts"), choices=byId("nt6-choices");
  const status=byId("nt6-status"), load=byId("nt6-load"), confirm=byId("nt6-confirm");
  let version=null, credential="", pending=false;
  async function run(task) {
    if(pending)return;
    pending=true;choices.disabled=true;load.disabled=true;
    try { await task(); }
    catch (_) { version=null;credential="";status.textContent="Không xác minh được kết quả. Tải lại trước khi thử lại."; }
    finally { pending=false;load.disabled=false;choices.disabled=version===null; }
  }
  async function send(method, body) {
    const response=await fetch("/operator/nt6", {method, body, cache:"no-store",credentials:"omit",
      headers:{"Authorization":"Bearer "+credential,"Content-Type":"application/json"}});
    if(!response.ok)throw new Error("request rejected");
    return response.json();
  }
  load.addEventListener("click",()=>run(async()=>{
    credential=token.value;token.value="";confirm.checked=false;
    if(!/^[0-9a-f]{64}$/.test(credential))throw new Error("invalid credential");
    const model=await send("GET");
    const current=model.catalog;
    version=current?.version??0;
    const selected=new Set(current?.entries.map(entry=>entry.host)??[]);
    hosts.replaceChildren();
    for(const [host,entry] of Object.entries(model.reviewed_hosts)){
      const line=document.createElement("p"), label=document.createElement("label");
      const box=document.createElement("input");box.type="checkbox";box.value=host;box.checked=selected.has(host);
      label.append(box,document.createTextNode(" "+host));
      const source=document.createElement("a");source.href=entry.source;source.textContent="Nguồn xác minh";
      source.target="_blank";source.rel="noopener noreferrer";
      line.append(label,document.createTextNode(" · "),source);
      hosts.append(line);
    }
    status.textContent=version?"Phiên bản hiện tại: "+version:"Chưa xuất bản.";
  }));
  byId("nt6-admin").addEventListener("submit",event=>{
    event.preventDefault();
    if(version===null||!confirm.checked)return;
    run(async()=>{
      const value={expected_version:version,hosts:[...hosts.querySelectorAll(":checked")].map(box=>box.value)};
      const result=await send("POST",JSON.stringify(value));
      status.textContent="Đã xuất bản phiên bản "+result.version+". Hồ sơ thiết bị cập nhật: "+result.device_policies_updated+". Chưa xác nhận Agent đã áp dụng.";
      version=null;credential="";confirm.checked=false;
    });
  });
  window.addEventListener("pagehide",()=>{version=null;credential="";token.value="";choices.disabled=true;});
})();
