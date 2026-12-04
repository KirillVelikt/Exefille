const $ = selector => document.querySelector(selector);
let conversationId = null, busy = false;
async function api(url, options = {}) {
  const headers = {...(options.body instanceof FormData ? {} : {"Content-Type":"application/json"}), ...(options.headers || {})};
  const response = await fetch(url, {...options, headers});
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || "Ошибка сервера");
  return data;
}
function addMessage(role, content) {
  $("#welcome").hidden = true;
  const item=document.createElement("article");item.className="message "+role;
  const avatar=document.createElement("div");avatar.className="message-avatar";avatar.textContent=role==="user"?"K":"✳";
  const body=document.createElement("div");body.className="message-body";
  const label=document.createElement("div");label.className="message-label";label.textContent=role==="user"?"ВЫ":"EXEFILLE AI";
  const text=document.createElement("div");text.className="message-content";text.textContent=content;
  body.append(label,text);item.append(avatar,body);$("#messages").append(item);$("#chat").scrollTop=$("#chat").scrollHeight;return text;
}
async function refreshHistory() {
  const chats=await api("/api/conversations");$("#history").replaceChildren();
  chats.forEach(chat=>{const button=document.createElement("button");button.className="history-item"+(chat.id===conversationId?" active":"");button.textContent=chat.title||"Новый диалог";
    button.onclick=async()=>{conversationId=chat.id;$("#messages").replaceChildren();const messages=await api("/api/conversations/"+encodeURIComponent(chat.id)+"/messages");messages.forEach(m=>addMessage(m.role,m.content));$("#chat-title").textContent=chat.title||"Диалог";refreshHistory();};
    $("#history").append(button);});
}
async function send(text) {
  if(busy)return;const prompt=(text??$("#prompt").value).trim();if(!prompt)return;
  $("#prompt").value="";busy=true;$("#send").disabled=true;$("#working").hidden=false;addMessage("user",prompt);
  const placeholder=addMessage("assistant","Формирую ответ…");
  try{const result=await api("/api/chat",{method:"POST",body:JSON.stringify({message:prompt,conversation_id:conversationId})});conversationId=result.conversation_id;placeholder.textContent=result.answer;$("#chat-title").textContent=prompt.slice(0,42);await refreshHistory();}
  catch(error){placeholder.textContent="Не удалось выполнить запрос: "+error.message;}
  finally{busy=false;$("#send").disabled=false;$("#working").hidden=true;$("#prompt").focus();}
}
async function loadSettings(){
  const c=await api("/api/config");$("#provider").value=c.provider;$("#base-url").value=c.base_url;$("#model-name").value=c.model;$("#vision-model").value=c.vision_model;
  $("#temperature").value=c.temperature;$("#temperature-value").value=c.temperature;$("#remember").checked=c.remember_conversations;$("#api-key").value="";
  $("#status").textContent=c.provider+" · "+c.model;$("#model-label").textContent=c.provider==="ollama"?"Локальная модель":"Облачная модель";
}
async function showSettings(){await loadSettings();$("#settings-dialog").showModal();}
async function showMemories(){
  const list=await api("/api/memories");$("#memory-list").replaceChildren();
  list.forEach(item=>{const row=document.createElement("div");row.className="data-row";const text=document.createElement("span");text.textContent=item.content;const del=document.createElement("button");del.textContent="Удалить";del.onclick=async()=>{await api("/api/memories/"+item.id,{method:"DELETE"});showMemories();};row.append(text,del);$("#memory-list").append(row);});
  if(!$("#memory-dialog").open)$("#memory-dialog").showModal();
}
async function showKnowledge(){
  const docs=await api("/api/knowledge");$("#knowledge-list").replaceChildren();
  docs.forEach(doc=>{const row=document.createElement("div");row.className="data-row";const name=document.createElement("span");name.textContent=doc.filename;row.append(name);$("#knowledge-list").append(row);});
  if(!$("#knowledge-dialog").open)$("#knowledge-dialog").showModal();
}
$("#send").onclick=()=>send();
$("#prompt").addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();send();}});
$("#prompt").addEventListener("input",e=>{e.target.style.height="auto";e.target.style.height=Math.min(e.target.scrollHeight,160)+"px";});
document.querySelectorAll("[data-prompt]").forEach(b=>b.onclick=()=>send(b.dataset.prompt));
$("#new").onclick=()=>{conversationId=null;$("#messages").replaceChildren();$("#welcome").hidden=false;$("#chat-title").textContent="Новый диалог";refreshHistory();};
$("#settings").onclick=showSettings;$("#memory").onclick=showMemories;$("#knowledge").onclick=showKnowledge;
$("#temperature").oninput=e=>$("#temperature-value").value=e.target.value;
$("#save-settings").onclick=async e=>{e.preventDefault();try{await api("/api/config",{method:"PUT",body:JSON.stringify({provider:$("#provider").value,base_url:$("#base-url").value,model:$("#model-name").value,vision_model:$("#vision-model").value,api_key:$("#api-key").value||null,temperature:Number($("#temperature").value),remember_conversations:$("#remember").checked})});$("#settings-dialog").close();await loadSettings();}catch(error){alert(error.message);}};
$("#add-memory").onclick=async e=>{e.preventDefault();const value=$("#memory-input").value.trim();if(!value)return;await api("/api/memories",{method:"POST",body:JSON.stringify({content:value})});$("#memory-input").value="";await showMemories();};
$("#attach").onclick=()=>$("#file").click();$("#choose-file").onclick=e=>{e.preventDefault();$("#file").click();};
$("#file").onchange=async e=>{const file=e.target.files[0];if(!file)return;const form=new FormData();form.append("file",file);try{await api("/api/knowledge",{method:"POST",body:form});alert("Документ добавлен в базу знаний.");await showKnowledge();}catch(error){alert(error.message);}finally{e.target.value="";}};
(async()=>{try{await api("/api/health");await loadSettings();await refreshHistory();}catch(error){$("#status").textContent="Сервер не подключён";console.error(error);}})();
if("serviceWorker"in navigator)navigator.serviceWorker.register("/static/sw.js").catch(()=>{});
