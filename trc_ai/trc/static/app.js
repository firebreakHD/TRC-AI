const byId = (id) => document.getElementById(id);
const bytes = new Intl.NumberFormat("de-DE", { maximumFractionDigits: 2 });
let token = "";
let accessRole = "";
let refreshSeconds = 15;
let timer;
let session = new AbortController();

function uiHeaders() {
  return token ? {"X-TRC-UI":"1", Authorization:`Bearer ${token}`} : {"X-TRC-UI":"1"};
}

async function api(path, options = {}) {
  const { timeout = 8000, ...request } = options;
  const response = await fetch(new URL(`./api/v1/${path}`, document.baseURI), {
    ...request,
    signal: AbortSignal.any([session.signal, AbortSignal.timeout(timeout)]),
    headers: { ...uiHeaders(), ...options.headers },
  });
  const result = await response.json().catch(() => null);
  if (!response.ok || !result) {
    throw Object.assign(new Error(result?.error?.message || "Der Dienst ist nicht erreichbar."), { status:response.status });
  }
  return result;
}

function renderStatus(data) {
  const resource = data.resources;
  const gib = (value) => `${bytes.format(value / 1024 ** 3)} GiB`;
  byId("version").textContent = data.version;
  byId("database").textContent = `${data.postgresql.version} · ${bytes.format(data.postgresql.database_bytes / 1024 ** 2)} MiB`;
  byId("qdrant").textContent = data.qdrant.available
    ? `${data.qdrant.version} · ${data.qdrant.collections} Collections`
    : "Nicht erreichbar";
  byId("cpu").textContent = resource.visible_cpu_count;
  byId("load").textContent = bytes.format(resource.system_load_1m);
  byId("memory").textContent = `${gib(resource.system_memory_available_bytes)} / ${gib(resource.system_memory_total_bytes)}`;
  byId("disk").textContent = `${gib(resource.data_disk_free_bytes)} / ${gib(resource.data_disk_total_bytes)}`;
  byId("status").textContent = "System erreichbar";
}

async function poll() {
  const signal = session.signal;
  try {
    const data = await api("system/status");
    if (!signal.aborted) renderStatus(data);
  } catch {
    if (!signal.aborted) byId("status").textContent = "Statusabfrage fehlgeschlagen";
  } finally {
    if (!signal.aborted) timer = setTimeout(poll, refreshSeconds * 1000);
  }
}

function navigate() {
  const pages = ["chat", "tau-view", "briefing", "routing", "uebersicht", "dokumente", "betrieb", "system", "netzwerk", "backup", "tau"];
  const hash = location.hash.slice(1);
  const page = pages.includes(hash) && (["chat", "tau-view"].includes(hash) || accessRole === "admin") ? hash : "chat";
  for (const id of pages) {
    byId(id).hidden = id !== page;
    for (const link of document.querySelectorAll(`a[href="#${id}"]`)) {
      if (id === page) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    }
  }
  if (accessRole) window.intelligence?.navigate(page);
  if (accessRole==="admin" && ["dokumente"].includes(page)) void window.obsidian?.load();
  if (page === "briefing") void window.briefing?.load();
  if (page === "dokumente" && accessRole) void loadDocuments();
  if (page === "betrieb" && accessRole) void loadBackend();
  if (page === "netzwerk" && accessRole) void window.integrations?.load();
  if (page === "backup") void window.trcBackup?.load();
  if (page === "tau" && accessRole === "admin") void window.intelligence?.loadTauAdmin();
}
window.addEventListener("hashchange", () => { window.setupWizard?.close(); navigate(); });

async function signIn(accessToken = "") {
  token = accessToken;
  try {
    const identity = await api("intelligence/session");
    if (identity.role === "admin") {
      const { values, schema } = await api("admin/preferences");
      const field = schema.properties.refresh_seconds;
      byId("refresh").min = field.minimum;
      byId("refresh").max = field.maximum;
      byId("refresh").value = values.refresh_seconds;
      byId("refresh-label").textContent = field.title;
      byId("refresh-description").textContent = field.description;
      refreshSeconds = values.refresh_seconds;
    }
    accessRole = identity.role;
    for (const element of document.querySelectorAll("aside [data-admin]")) element.hidden = accessRole !== "admin";
    for (const element of document.querySelectorAll("[data-mobile-admin]")) element.hidden = accessRole !== "admin";
    byId("logout").hidden = identity.auth_method === "home_assistant";
    byId("sidebar").hidden = false;
    byId("app-bar").hidden = false;
    byId("mobile-page-nav").hidden = false;
    byId("login").hidden = true;
    byId("workspace").hidden = false;
    window.intelligence?.login(identity);
    byId("login-form").reset();
    byId("login-message").textContent = "";
    navigate();
    if (accessToken) byId("sidebar-toggle").focus({preventScroll:true});
    if (accessRole === "admin") void poll();
  } catch (error) {
    token = "";
    accessRole = "";
    byId("login-form").hidden = false;
    byId("login-hint").hidden = false;
    byId("login-message").textContent = !accessToken && error.status === 401 ? "" : error.message;
  }
}

window.addEventListener("DOMContentLoaded", () => void signIn(), {once:true});
byId("login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = event.submitter;
  button.disabled = true;
  byId("login-message").textContent = "Anmeldung wird geprüft …";
  try { await signIn(byId("token").value.trim()); }
  finally { button.disabled = false; }
});

byId("logout").addEventListener("click", () => {
  session.abort();
  session = new AbortController();
  clearTimeout(timer);
  token = "";
  accessRole = "";
  window.intelligence?.logout();
  window.setupWizard?.close();
  window.obsidian?.reset();
  window.trcBackup?.reset();
  window.briefing?.reset();
  byId("sidebar").hidden = true;
  byId("app-bar").hidden = true;
  byId("mobile-page-nav").hidden = true;
  byId("document-upload").reset();
  for (const id of ["document-list", "documents-message", "backend-errors", "backend-message", "backend-jobs"]) byId(id).replaceChildren();
  byId("backend-pause").disabled = true;
  byId("documents-next").hidden = true;
  window.integrations?.reset();
  for (const item of document.querySelectorAll("dd, #status, #preferences-message")) item.textContent = "";
  byId("workspace").hidden = true;
  byId("login").hidden = false;
  byId("token").focus();
});

byId("preferences").addEventListener("submit", async (event) => {
  event.preventDefault();
  const signal = session.signal;
  const button = event.submitter;
  button.disabled = true;
  const message = byId("preferences-message");
  try {
    const data = await api("admin/preferences", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ schema_version: 1, refresh_seconds: byId("refresh").valueAsNumber }),
    });
    if (signal.aborted) return;
    refreshSeconds = data.refresh_seconds;
    message.textContent = "Einstellungen gespeichert.";
  } catch (error) {
    if (!signal.aborted) message.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

const jsonBody = (method, data) => ({
  method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(data),
});
const stateLabels = {
  idle: "Bereit", starting: "Startet", processing: "Verarbeitet", embedding: "Berechnet Vektoren",
  repairing: "Gleicht Vektorindex ab", paused: "Pausiert", pending: "Wartet", running: "In Arbeit", done: "Indexiert", failed: "Fehlgeschlagen",
};
async function perform(button, output, operation) {
  const signal = session.signal;
  button.disabled = true;
  output.textContent = "Wird geladen …";
  try {
    return await operation(signal);
  } catch (error) {
    if (!signal.aborted) output.textContent = error.message;
  } finally {
    button.disabled = false;
  }
}

let documentCursor;
async function loadDocuments(append = false) {
  const signal = session.signal;
  const message = byId("documents-message");
  try {
    const filters = new URLSearchParams({q: byId("document-search").value.trim()});
    if (append && documentCursor) filters.set("after",documentCursor);
    filters.set("source",byId("document-source").value);
    const suffix = "?" + filters;
    const { documents, next } = await api("knowledge/documents" + suffix);
    if (signal.aborted) return;
    const list = byId("document-list");
    if (!append) list.replaceChildren();
    documentCursor = next;
    byId("documents-next").hidden = !next;
    message.textContent = documents.length || append ? "" : "Noch keine Dokumente vorgemerkt.";
    for (const row of documents) {
      const item = document.createElement("li");
      const title = document.createElement("strong");
      title.textContent = row.path;
      if (row.path.startsWith("obsidian-")) title.textContent = "Obsidian · "+row.path.split("/").slice(1).join("/");
      const meta = document.createElement("p");
      meta.textContent = `${stateLabels[row.state] || row.state} · ${row.chunks} Segmente`;
      if (row.error_code) meta.append(` · ${row.error_code}`);
      const actions = document.createElement("div");
      actions.className = "document-actions";
      if (row.state === "done") {
        const ask = document.createElement("button");
        ask.type = "button";
        ask.textContent = "Im Chat fragen";
        ask.addEventListener("click", () => void window.intelligence.fromDocument(row.path));
        actions.append(ask);
        if (row.path.startsWith("obsidian-") && row.path.toLowerCase().endsWith(".md")) {
          const preview=document.createElement("button");
          preview.type="button"; preview.textContent="Notizvorschau";
          preview.addEventListener("click",()=>void window.obsidian.preview(row.path));
          actions.append(preview);
        }
      }
      if (row.state === "failed" || row.state === "done") {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "secondary-button";
        button.textContent = row.state === "failed" ? "Wiederholen" : "Neu indexieren";
        button.addEventListener("click", () => void perform(button, message, async current => {
          await api("knowledge/retry", jsonBody("POST", { path: row.path, reindex: row.state === "done" }));
          if (!current.aborted) await loadDocuments();
        }));
        actions.append(button);
      }
      item.append(title, meta);
      if (actions.childElementCount) item.append(actions);
      list.append(item);
    }
  } catch (error) {
    if (!signal.aborted) message.textContent = error.message;
  }
}

byId("document-source").addEventListener("change",()=>void loadDocuments());
byId("documents-next").addEventListener("click", () => void loadDocuments(true));
byId("document-search").addEventListener("input", () => void loadDocuments());
byId("documents-refresh").addEventListener("click", () => void loadDocuments());
byId("document-upload").addEventListener("submit", event => {
  event.preventDefault();
  const file = byId("document-file").files[0];
  if (!file) return;
  const message = byId("documents-message");
  void perform(event.submitter, message, async signal => {
    const result = await api("knowledge/documents/" + encodeURIComponent(file.name), {
      method: "PUT", headers: { "Content-Type": "application/octet-stream" }, timeout: 95000, body: file,
    });
    if (signal.aborted) return;
    byId("document-upload").reset();
    await loadDocuments();
    if (!signal.aborted) message.textContent = result.queued ? "Dokument zur Verarbeitung vorgemerkt." : "Diese Dateiversion ist bereits vorgemerkt.";
  });
});

let paused = false;
async function loadBackend() {
  const signal = session.signal;
  const message = byId("backend-message");
  try {
    const [system, knowledge] = await Promise.all([api("system/status"), api("knowledge/status")]);
    if (signal.aborted) return;
    const { worker, configuration: config } = knowledge;
    byId("backend-db").textContent = system.postgresql.version;
    byId("backend-vector").textContent = system.qdrant.available ? system.qdrant.version : "Nicht erreichbar";
    byId("backend-documents").textContent = knowledge.documents;
    byId("backend-worker").textContent = worker?.alive ? stateLabels[worker.phase] : "Kein aktuelles Signal";
    if (worker?.detail) byId("backend-worker").append(` · ${worker.detail}`);
    paused = worker?.paused === true;
    byId("backend-pause").textContent = paused ? "Verarbeitung fortsetzen" : "Verarbeitung pausieren";
    byId("backend-pause").disabled = false;
    byId("backend-embed").textContent = `${config.rag_embed_model} · ${config.rag_dimensions} Dimensionen`;
    byId("backend-model").textContent = config.rag_chat_model || "Noch kein Modell gewählt";
    byId("backend-jobs").textContent = Object.entries(knowledge.jobs).map(([state, number]) => `${stateLabels[state]} ${number}`).join(" · ") || "Keine Aufträge.";
    const errors = Object.entries(knowledge.errors);
    byId("backend-errors").replaceChildren(...errors.map(([code, count]) => {
      const item = document.createElement("li");
      item.textContent = `${code} · ${count}`;
      return item;
    }));
    message.textContent = "";
  } catch (error) {
    if (!signal.aborted) message.textContent = error.message;
  }
}

byId("backend-repair").addEventListener("click", event => {
  const message = byId("backend-message");
  void perform(event.currentTarget, message, async signal => {
    await api("knowledge/index/repair", { method: "POST" });
    if (!signal.aborted) message.textContent = "Indexabgleich angefordert. Eine pausierte Verarbeitung zuerst fortsetzen.";
  });
});

byId("backend-refresh").addEventListener("click", () => void loadBackend());
byId("backend-pause").addEventListener("click", event => {
  void perform(event.currentTarget, byId("backend-message"), async signal => {
    await api("knowledge/worker", jsonBody("PUT", { paused: !paused }));
    if (!signal.aborted) await loadBackend();
  });
});

navigate();
