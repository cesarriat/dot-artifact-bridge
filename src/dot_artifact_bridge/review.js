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
function openQueue(parts,token) {
  session = {url:"/v8/"+parts.join("/"),token,label:parts.join(" / ")};
  el("token").value = "";
  load(session);
}
let config;
const b64 = bytes => btoa(String.fromCharCode(...bytes)).replaceAll("+","-").replaceAll("/","_").replaceAll("=","");
const random = () => b64(crypto.getRandomValues(new Uint8Array(32)));
async function start() {
  const query = new URLSearchParams(location.search);
  if (location.search) history.replaceState(null,"","/");
  config = await (await fetch("/login/config",{redirect:"error"})).json();
  if (config.enabled) {
    if (location.origin !== config.origin) throw Error();
    el("tokenLabel").hidden = true;
    el("tokenLabel").style.display = "none";
    el("connect").textContent = "Iniciar sesión";
    el("help").textContent = "Autorizá la revisión con tu proveedor de identidad.";
    if (query.has("code") || query.has("error")) {
      const pending = JSON.parse(sessionStorage.getItem("reviewPKCE"));
      sessionStorage.removeItem("reviewPKCE");
      if (!pending || pending.state !== query.get("state") || query.has("error") ||
          Date.now()-pending.at > 300000 || pending.issuer !== config.issuer ||
          (query.has("iss") && query.get("iss") !== config.issuer)) throw Error();
      const result = await fetch("/login/exchange",{method:"POST",redirect:"error",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({code:query.get("code"),verifier:pending.verifier})});
      if (!result.ok) throw Error();
      openQueue(pending.parts,(await result.json()).access_token);
    }
  }
  el("connect").disabled = false;
}
start().catch(() => {
  el("status").textContent = "No se pudo iniciar sesión. Recargá la página para volver a intentar.";
});
el("connect").onclick = async () => {
  const parts = ["tenant","project"].map(id => el(id).value.trim());
  if (!parts.every(x => /^[a-z][a-z0-9-]{0,79}$/.test(x)) || (!config.enabled && !el("token").value.trim())) {
    el("status").textContent = "Revisá la organización, el proyecto y el token.";
    return;
  }
  if (!config.enabled) return openQueue(parts,el("token").value.trim());
  const state = random(), verifier = random();
  const challenge = b64(new Uint8Array(await crypto.subtle.digest("SHA-256",new TextEncoder().encode(verifier))));
  sessionStorage.setItem("reviewPKCE", JSON.stringify({state,verifier,parts,issuer:config.issuer,at:Date.now()}));
  const url = new URL(config.authorize);
  url.search = new URLSearchParams({response_type:"code",client_id:config.client,
    redirect_uri:config.origin+"/",resource:config.resource,scope:"bridge:review",
    state,code_challenge:challenge,code_challenge_method:"S256"});
  location.assign(url);
};
el("refresh").onclick = () => load(session);
el("exit").onclick = exit;
window.addEventListener("pagehide",exit);
