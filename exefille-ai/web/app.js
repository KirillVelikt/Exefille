const $ = selector => document.querySelector(selector);
let conversationId = null, busy = false, config = null;
async function api(url, options = {}) {
  const headers = {...(options.body instanceof FormData ? {} : {"Content-Type":"application/json"}), ...(options.headers || {})};
  const response = await fetch(url, {...options, headers});
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || "Ошибка сервера");
  return data;
}
function addMessage(role, content) {
  $("#welcome").hidden = true;
  const item = document.createElement("article");
  item.className = "message " + role;
  const avatar = document.createElement("div"); avatar.className = "message-avatar";
  avatar.textContent = role === "user" ? "K" : "✳";
  const body = document.createElement("div"); body.className = "message-body";
  const label = document.createElement("div"); label.className = "message-label";
  label.textContent = role === "user" ? "ВЫ" : "EXEFILLE AI";
  const text = document.createElement("div"); text.className = "message-content"; text.textContent = content;
  body.append(label, text); item.append(avatar, body); $("#messages").append(item);
  $("#chat").scrollTop = $("#chat").scrollHeight;
  return text;
}
async function refreshHistory() {
  const chats = await api("/api/conversations");
  $("#history").replaceChildren();
  chats.forEach(chat => {
    const button = document.createElement("button");
    button.className = "history-item" + (chat.id === conversationId ? " active" : "");
    button.textContent = chat.title || "Новый диалог";
    button.onclick = async () => {
      conversationId = chat.id; $("#messages").replaceChildren();
      const messages = await api("/api/conversations/" + encodeURIComponent(chat.id) + "/messages");
      messages.forEach(message => addMessage(message.role, message.content));
      $("#chat-title").textContent = chat.title || "Диалог";
      refreshHistory();
    };
    $("#history").append(button);
  });
}
async function send(text) {
  if (busy) return;
  const prompt = (text ?? $("#prompt").value).trim();
  if (!prompt) return;
  $("#prompt").value = ""; busy = true; $("#send").disabled = true; $("#working").hidden = false;
  addMessage("user", prompt);
  const placeholder = addMessage("assistant", "Формирую ответ…");
  try {
    const result = await api("/api/chat", {method:"POST", body:JSON.stringify({message:prompt, conversation_id:conversationId})});
    conversationId = result.conversation_id; placeholder.textContent = result.answer;
    $("#chat-title").textContent = prompt.slice(0, 42);
    await refreshHistory();
  } catch (error) {
    placeholder.textContent = "Не удалось выполнить запрос: " + error.message;
  } finally {
    busy = false; $("#send").disabled = false; $("#working").hidden = true; $("#prompt").focus();
  }
}
async function loadSettings() {
  config = await api("/api/config");
  $("#provider").value = config.provider; $("#base-url").value = config.base_url;
  $("#model-name").value = config.model; $("#vision-model").value = config.vision_model;
  $("#temperature").value = config.temperature; $("#temperature-value").value = config.temperature;
  $("#remember").checked = config.remember_conversations;
  $("#api-key").value = "";
  $("#status").textContent = config.provider + " · " + config.model;
  $("#model-label").textContent = config.provider === "ollama" ? "Локальная модель" : "Облачная модель";
}
async function showSettings() { await loadSettings(); $("#settings-dialog").showModal(); }
async function showMemories() {
  const list = await api("/api/memories"); $("#memory-list").replaceChildren();
  list.forEach(item => {
    const row = document.createElement("div"); row.className = "data-row";
    const text = document.createElement("span"); text.textContent = item.content;
    const del = document.createElement("button"); del.textContent = "Удалить"; del.onclick = async () => { await api("/api/memories/" + item.id,{method:"DELETE"}); showMemories(); };
    row.append(text,del); $("#memory-list").append(row);
  });
  $("#memory-dialog").showModal();
}
async function showKnowledge() {
  const docs = await api("/api/knowledge"); $("#knowledge-list").replaceChildren();
  docs.forEach(doc => { const row = document.createElement("div"); row.className="data-row"; const name=document.createElement("span");name.textContent=doc.filename;row.append(name);$("#knowledge-list").append(row); });
  $("#knowledge-dialog").showModal();
}
$("#send").onclick = () => send();
$("#prompt").addEventListener("keydown", event => { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); send(); } });
$("#prompt").addEventListener("input", event => { event.target.style.height="auto"; event.target.style.height=Math.min(event.target.scrollHeight,160)+"px"; });
document.querySelectorAll("[data-prompt]").forEach(button => button.onclick = () => send(button.dataset.prompt));
$("#new").onclick = () => { conversationId=null; $("#messages").replaceChildren(); $("#welcome").hidden=false; $("#chat-title").textContent="Новый диалог"; refreshHistory(); };
$("#settings").onclick = showSettings;
$("#memory").onclick = showMemories;
$("#knowledge").onclick = showKnowledge;
$("#temperature").oninput = event => $("#temperature-value").value = event.target.value;
$("#save-settings").onclick = async event => {
  event.preventDefault();
  try {
    await api("/api/config",{method:"PUT",body:JSON.stringify({provider:$("#provider").value,base_url:$("#base-url").value,model:$("#model-name").value,vision_model:$("#vision-model").value,api_key:$("#api-key").value||null,temperature:Number($("#temperature").value),remember_conversations:$("#remember").checked})});
    $("#settings-dialog").close(); await loadSettings();
  } catch(error) { alert(error.message); }
};
$("#add-memory").onclick = async event => {
  event.preventDefault(); const value=$("#memory-input").value.trim(); if(!value)return;
  await api("/api/memories",{method:"POST",body:JSON.stringify({content:value})}); $("#memory-input").value=""; showMemories();
};
$("#attach").onclick = () => $("#file").click();
$("#choose-file").onclick = event => { event.preventDefault(); $("#file").click(); };
$("#file").onchange = async event => {
  const file=event.target.files[0]; if(!file)return;
  const form=new FormData(); form.append("file",file);
  try { await api("/api/knowledge",{method:"POST",body:form}); alert("Документ добавлен в базу знаний."); await showKnowledge(); }
  catch(error) { alert(error.message); } finally { event.target.value=""; }
};
(async()=>{try{await api("/api/health");await loadSettings();await refreshHistory();}catch(error){$("#status").textContent="Сервер не подключён";console.error(error);}})();
if ("serviceWorker" in navigator) navigator.serviceWorker.register("/static/sw.js").catch(()=>{});
