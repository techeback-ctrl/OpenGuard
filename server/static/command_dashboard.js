"use strict";
(() => {
  const root=document.getElementById("command-dashboard");
  if(!root)return;
  const byId=id=>document.getElementById(id), fields=byId("command-fields"), form=byId("command-form");
  const notice=byId("command-notice"), retry=byId("retry-command"), list=byId("command-list");
  const route="/parent/devices/"+encodeURIComponent(root.dataset.device)+"/commands";
  const labels={lock:"Khóa",unlock:"Mở khóa",add15:"+15 phút"};
  const states={queued:"Chờ thiết bị phản hồi",applied:"Ứng dụng đã xác nhận",rejected:"Ứng dụng đã từ chối",expired:"Hết hạn"};
  let pending=null,busy=false,reading=false,generation=0,authorized=false;
  function display(model){
    if(model.device_id!==root.dataset.device||!Array.isArray(model.commands))throw new Error("scope");
    const incoming = document.createDocumentFragment();
    if(!model.commands.length) incoming.append("Chưa có lệnh.");
    model.commands.forEach(value=>{
      const row=document.createElement("article");row.className="command-row";
      row.dataset.status=value.status;row.dataset.kind=value.kind;row.dataset.commandId=value.command_id;
      const title=document.createElement("strong");title.textContent=labels[value.kind]+" · "+states[value.status];
      const time=document.createElement("p");time.className="muted";
      time.textContent=new Date(value.issued_at/1000).toLocaleString("vi-VN",{timeZone:"Asia/Ho_Chi_Minh"})+" · "+value.command_id;
      row.append(title,time);
      if(value.delivery_uncertain){
        const uncertain=document.createElement("p");uncertain.textContent="Đã gửi, chưa xác minh kết quả. Không tạo lệnh trùng.";row.append(uncertain);
      }
      if(value.receipt){
        const receipt=document.createElement("p");receipt.textContent="Phản hồi từ ứng dụng · Khóa thủ công: "+(value.receipt.manual_locked?"Có":"Không")+" · Cộng "+value.receipt.added_sec+" giây.";row.append(receipt);
      }
      incoming.append(row);
    });
    const nodes = Array.from(incoming.childNodes);
    if (nodes.length !== list.childNodes.length || nodes.some((node,i) => !node.isEqualNode(list.childNodes[i]))) {
      list.replaceChildren(incoming);
    }
  }
  async function refresh(){
    if(reading||busy||document.hidden)return;
    reading=true;const epoch=generation;
    try{
      const response=await fetch(route,{credentials:"same-origin",cache:"no-store"});
      if(!response.ok)throw new Error("rejected");
      const model=await response.json();
      if(epoch!==generation)return;
      display(model);authorized=true;
      if(!pending){fields.disabled=false;notice.textContent="Đã cập nhật trạng thái lệnh.";}
    }catch(_){
      if(epoch===generation){authorized=false;fields.disabled=true;list.replaceChildren();notice.textContent="Không xác minh được trạng thái. Hãy kết nối lại.";}
    }finally{reading=false;}
  }
  async function send(){
    if(!pending||busy||!authorized)return;
    const value=pending,epoch=generation;busy=true;fields.disabled=true;retry.hidden=true;
    notice.textContent="Đang gửi lệnh...";
    try{
      const response=await fetch("/commands",{method:"POST",credentials:"same-origin",cache:"no-store",
        headers:{"Content-Type":"application/json","X-CSRF-Token":root.dataset.csrf},body:JSON.stringify(value)});
      if(epoch!==generation)return;
      if(!response.ok)throw new Error("rejected");
      const receipt=await response.json();
      if(receipt.command_id!==value.command_id||receipt.device_id!==value.device_id)throw new Error("scope");
      if(epoch!==generation)return;
      pending=null;form.reset();notice.textContent="Máy chủ đã nhận lệnh. Đang kiểm tra phản hồi từ thiết bị.";
    }catch(_){
      if(epoch===generation){notice.textContent="Chưa xác minh được kết quả. Chỉ thử lại cùng mã lệnh; không tạo lệnh trùng.";retry.hidden=false;}
    }finally{busy=false;if(epoch===generation)refresh();}
  }
  if (["#lock", "#add15"].includes(location.hash)) form.elements.kind.value = location.hash.slice(1);
  form.addEventListener("submit",event=>{
    event.preventDefault();
    if(!authorized||busy||pending||!form.checkValidity())return;
    pending={command_id:crypto.randomUUID(),device_id:root.dataset.device,kind:form.elements.kind.value};
    send();
  });
  retry.addEventListener("click",send);
  byId("refresh-commands").addEventListener("click",refresh);
  window.addEventListener("offline",()=>{generation++;authorized=false;fields.disabled=true;list.replaceChildren();notice.textContent="Mất kết nối. Chưa xác minh được trạng thái.";if(pending)retry.hidden=false;});
  window.addEventListener("online",refresh);
  window.addEventListener("pagehide",()=>{generation++;authorized=false;fields.disabled=true;list.replaceChildren();form.reset();});
  window.addEventListener("pageshow",event=>{if(event.persisted)refresh();});
  document.addEventListener("visibilitychange",()=>{if(document.hidden){generation++;authorized=false;fields.disabled=true;list.replaceChildren();if(pending)retry.hidden=false;}else refresh();});
  setInterval(refresh,1500);
  refresh();
})();
