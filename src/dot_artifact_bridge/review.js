"use strict";
const el = id => document.getElementById(id);
let session;
function exit() {
  session = null;
  el("token").value = "";
  el("queue").replaceChildren();
  el("toolbar").style.display = "none";
  el("login").hidden = false;
  el("status").textContent = "";
}
function node(type, text) {
  const item = document.createElement(type);
  item.textContent = text;
  return item;
}
async function load(s, action = "") {
  const status = el("status");
  if (!s || session !== s || s.busy) return;
  s.busy = true;
  el("queue").replaceChildren();
  status.textContent = "Consultando…";
  try {
    const headers = {Authorization:"Bearer " + s.token};
    if (action) {
      const result = await fetch(s.url + action, {method:"POST",headers, redirect:"error"});
      if (!result.ok) throw Error(result.status);
      if (session !== s) return;
    }
    const response = await fetch(s.url + "/pending", {headers,redirect:"error"});
    if (!response.ok) throw Error(response.status);
    const rows = await response.json();
    if (session !== s) return;
    el("login").hidden = true;
    el("toolbar").style.display = "flex";
    el("workspace").textContent = s.label;
    status.textContent = (action ? "Decisión registrada. " : "") +
      (rows.length ? "Pendientes en pantalla · " + rows.length : "Bandeja al día");
    for (const row of rows) {
      const card = document.createElement("article");
      const bar = document.createElement("nav");
      card.append(node("h2",row.candidate.payload.title || row.candidate.kind),
        node("small",row.id),node("pre",JSON.stringify(row.candidate,null,2)));
      for (const [verb,label] of [["reject","Rechazar"],["approve","Aprobar"]]) {
        const button = node("button",label);
        if (verb === "reject") button.className = "secondary";
        button.onclick = () => {
          if (confirm("¿" + label.toLowerCase() + " la propuesta " + row.id.slice(0,12) + "?"))
            load(s,"/review/"+row.id+"/"+verb);
        };
        bar.append(button);
      }
      card.append(bar);
      el("queue").append(card);
    }
  } catch (error) {
    if (session !== s) return;
    exit();
    status.textContent = "No se pudo confirmar el estado. Revisá los permisos y volvé a consultar antes de repetir una decisión.";
  } finally {s.busy = false;}
}
el("connect").onclick = () => {
  const parts = ["tenant","project"].map(id => el(id).value.trim());
  if (!parts.every(x => /^[a-z][a-z0-9-]{0,79}$/.test(x)) || !el("token").value.trim()) {
    el("status").textContent = "Revisá la organización, el proyecto y el token.";
    return;
  }
  session = {url:"/v8/"+parts.join("/"),token:el("token").value.trim(),label:parts.join(" / ")};
  el("token").value = "";
  load(session);
};
el("refresh").onclick = () => load(session);
el("exit").onclick = exit;
window.addEventListener("pagehide",exit);
