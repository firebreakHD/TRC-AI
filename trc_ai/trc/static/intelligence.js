/* Browser shell for the local chat. Content is rendered as text nodes. */
(() => {
  // Keep the app viewport fixed. Individual visual assets can implement their own zoom gestures.
  const isZoomSurface = event => event.target instanceof Element && event.target.closest("[data-zoom-surface]");
  document.addEventListener("wheel", event => {
    if ((event.ctrlKey || event.metaKey) && !isZoomSurface(event)) event.preventDefault();
  }, {passive:false});
  document.addEventListener("keydown", event => {
    if ((event.ctrlKey || event.metaKey) && ["+", "=", "-", "_", "0"].includes(event.key) && !isZoomSurface(event)) {
      event.preventDefault();
    }
  });
  document.addEventListener("touchmove", event => {
    if (event.touches.length > 1 && !isZoomSurface(event)) event.preventDefault();
  }, {passive:false});
  for (const eventName of ["gesturestart", "gesturechange"]) {
    window.addEventListener(eventName, event => {
      if (!isZoomSurface(event)) event.preventDefault();
    }, {passive:false});
  }

  const modes = { auto: "Automatisch", general: "Direkter Modellzugriff", knowledge: "Wissensdatenbank",
    documents: "Dokumente", market: "Marktdaten", home: "Home Assistant" };
  const tools = { ...modes, news: "Nachrichten", research: "Forschung", reports: "Berichte", system: "Systemstatus", memory:"Erinnerungen", context:"Aktueller Kontext",
    ha_action: "Geräte steuern", automation: "n8n-Bericht", calendar: "Kalender", tasks: "Aufgaben" };
  const routeLabel = route => ({ combined:"Mehrere Quellen", fast:"Direktantwort", ha_native:"Home Assistant", intelligent:"Intelligence Engine", agentic:"Hintergrundauftrag" })[route] || tools[route] || route;
  const status = { failed: "Fehlgeschlagen", cancelled: "Abgebrochen", interrupted: "Unterbrochen", acting: "Wird ausgeführt …" };
  const base = "intelligence/chats";
  const scroll = byId("chat-scroll");
  const notice = byId("chat-notice");
  const input = byId("chat-input");
  let identity, selected, detail, detailStream, files = [], requestID = "", sending = false;
  let historySequence = 0, detailSequence = 0, historyOffset = 0, older = [], settingsDraft;
  let currentPage = "chat";
  let renderingSignature = "";
  let tauFeedbackState = "", tauFeedbackUntil = 0, tauEventCursor = "", tauEventInitialized = false;
  const messageNodes = new Map();

  function signalTauFeedback(kind, message, intensity=1) {
    tauFeedbackState = kind;
    tauFeedbackUntil = Date.now() + (kind === "knowledge-loss" ? 3600000 : 5200);
    const banner = byId("chat-tau-feedback");
    banner.dataset.state = kind;
    banner.textContent = message;
    banner.hidden = false;
    document.querySelectorAll(".tau-message-avatar").forEach(avatar => { avatar.dataset.state = kind; });
    const stage = byId("tau-stage-visual");
    stage.dataset.state = kind;
    stage.style.setProperty("--tau-intensity", String(Math.max(1,Math.min(8,intensity))));
    const reaction = byId("tau-stage-reaction");
    reaction.textContent = message;
    reaction.hidden = false;
    byId("tau-view-status").textContent = "TAU · " + ({"knowledge-loss":"Verlustsignal","knowledge-received":"Neue Daten empfangen",recovery:"Erholung"}[kind] || "Bereit");
    byId("tau-stage-art").setAttribute("aria-label", "TAU visuelle Anzeige: " + message);
    window.setTimeout(() => {
      if (Date.now() < tauFeedbackUntil) return;
      banner.hidden = true;
      reaction.hidden = true;
      document.querySelectorAll(".tau-message-avatar").forEach(avatar => { delete avatar.dataset.state; });
      render();
    }, 5250);
  }

  function applyTauDisplayState(state) {
    const kind = state.visual_state === "loss" ? "knowledge-loss"
      : ["reward","receive"].includes(state.visual_state) ? "knowledge-received"
      : state.visual_state === "recovery" ? "recovery" : "";
    if (kind) signalTauFeedback(kind,state.reaction||"TAU-Zustand aktualisiert.",state.intensity);
    else {
      tauFeedbackUntil=0;tauFeedbackState="";
      byId("chat-tau-feedback").hidden=true;byId("tau-stage-reaction").hidden=true;
      document.querySelectorAll(".tau-message-avatar").forEach(avatar=>{delete avatar.dataset.state;});
      render();
    }
  }

  async function streamTauFeedback() {
    if (!identity || identity.role !== "admin" || session.signal.aborted) return;
    while (identity?.role === "admin" && !session.signal.aborted) {
      try {
        const response = await fetch(new URL(`./api/v1/admin/tau/events/stream?after_id=${tauEventCursor || 0}`,document.baseURI),
          {headers:{...uiHeaders(),Accept:"text/event-stream"},cache:"no-store",signal:session.signal});
        if (!response.ok || !response.body) throw Error("TAU-Ereignisstream nicht verfügbar");
        const reader=response.body.getReader(),decoder=new TextDecoder();let buffer="";
        while (!session.signal.aborted) {
          const {value,done}=await reader.read();if(done)break;buffer+=decoder.decode(value,{stream:true});let boundary;
          while ((boundary=buffer.indexOf("\n\n"))>=0) {
            const block=buffer.slice(0,boundary);buffer=buffer.slice(boundary+2);let event="message",data="",id="";
            for(const line of block.split(/\r?\n/)){if(line.startsWith("id:"))id=line.slice(3).trim();else if(line.startsWith("event:"))event=line.slice(6).trim();else if(line.startsWith("data:"))data+=line.slice(5).trim();}
            if(id&&/^\d+$/.test(id))tauEventCursor=id;
            if(!data)continue;const state=JSON.parse(data);
            if(event==="snapshot"){
              if(state.cursor)tauEventCursor=String(state.cursor);
              applyTauDisplayState(state);
              continue;
            }
            if(event!=="presentation")continue;
            applyTauDisplayState(state);
          }
        }
      } catch { if(session.signal.aborted)return; }
      await new Promise(resolve=>setTimeout(resolve,1500));
    }
  }

  function choice(label, value, disabled = false) {
    const item = new Option(label, value);
    item.disabled = disabled;
    return item;
  }

  function button(text, action, label = text) {
    const element = document.createElement("button");
    element.type = "button";
    element.textContent = text;
    element.setAttribute("aria-label", label);
    element.addEventListener("click", action);
    return element;
  }

  function theme(value) {
    document.documentElement.dataset.theme = value;
    byId("ui-theme").value = value;
  }
  theme(localStorage.getItem("trc-theme") || "system");
  byId("ui-theme").addEventListener("change", event => {
    theme(event.target.value);
    localStorage.setItem("trc-theme", event.target.value);
  });

  const mobile = matchMedia("(max-width: 48rem)");
  const sidebar = byId("sidebar");
  const sidebarToggle = byId("sidebar-toggle");
  const sidebarBackdrop = byId("sidebar-backdrop");
  let sidebarOpen = false;

  function updateTitle() {
    const title = detail?.chat.title || "Chat";
    byId("chat-title").textContent = title;
    const sectionTitle = byId(currentPage).querySelector("h1").textContent;
    const admin = document.body.classList.contains("admin-active");
    byId("app-bar-label").textContent = admin
      ? (mobile.matches && !sidebarOpen ? sectionTitle : "Verwaltung")
      : (mobile.matches && sidebarOpen ? "Verlauf" : sectionTitle);
  }

  function setSidebar(open, moveFocus = false) {
    sidebarOpen = open;
    const overlayOpen = open && mobile.matches;
    const menu = document.body.classList.contains("admin-active") ? "Verwaltung" : "Verlauf";
    const label = menu + (open ? " schließen" : " öffnen");
    document.body.classList.toggle("sidebar-collapsed", !open);
    sidebar.inert = !open;
    sidebarBackdrop.hidden = !overlayOpen;
    byId("workspace").inert = overlayOpen;
    sidebarToggle.setAttribute("aria-expanded", String(open));
    sidebarToggle.setAttribute("aria-label", label);
    sidebarToggle.title = label;
    sidebarToggle.querySelector("use").setAttribute("href", overlayOpen ? "#i-close" : "#i-panel");
    if (moveFocus) (overlayOpen ? sidebar : sidebarToggle).focus({preventScroll:true});
    updateTitle();
  }

  function restoreSidebar() {
    setSidebar(Boolean(identity) && !mobile.matches && localStorage.getItem("trc-sidebar") !== "closed");
  }
  restoreSidebar();
  sidebarToggle.addEventListener("click", () => {
    setSidebar(!sidebarOpen, mobile.matches);
    if (!mobile.matches) localStorage.setItem("trc-sidebar", sidebarOpen ? "open" : "closed");
  });
  mobile.addEventListener("change", restoreSidebar);
  sidebarBackdrop.addEventListener("click", () => setSidebar(false, true));
  sidebar.addEventListener("click", event => {
    if (mobile.matches && event.target.closest("a[href^='#']")) setSidebar(false, true);
  });
  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && sidebarOpen && mobile.matches) setSidebar(false, true);
  });

  let swipe;
  document.addEventListener("touchstart", event => {
    swipe = undefined;
    if (!identity || !mobile.matches || event.touches.length !== 1 ||
        event.target.closest("input, textarea, select, summary, pre, table")) return;
    const touch = event.touches[0];
    const opening = !sidebarOpen && currentPage === "chat" && touch.clientX >= 12 && touch.clientX <= 42;
    if (opening || (sidebarOpen && sidebar.contains(event.target))) {
      swipe = {id:touch.identifier, x:touch.clientX, y:touch.clientY, opening};
    }
  }, {passive:true});
  document.addEventListener("touchcancel", () => { swipe = undefined; }, {passive:true});
  document.addEventListener("touchend", event => {
    if (!swipe) return;
    const touch = Array.from(event.changedTouches).find(item => item.identifier === swipe.id);
    if (touch) {
      const dx = (touch.clientX - swipe.x) * (swipe.opening ? 1 : -1);
      const dy = Math.abs(touch.clientY - swipe.y);
      if (dx >= 64 && dy < dx * .55) setSidebar(swipe.opening, true);
    }
    swipe = undefined;
  }, {passive:true});

  const viewport = window.visualViewport;
  function fitViewport() {
    const height = mobile.matches && viewport?.scale === 1 && viewport.height < window.innerHeight - 80
      ? Math.round(viewport.height) + "px" : "";
    document.documentElement.style.setProperty("--viewport-height", height);
  }
  viewport?.addEventListener("resize", fitViewport);
  mobile.addEventListener("change", fitViewport);

  // Keep the conversation list visible. Management can be expanded for the current visit.

  function group(date) {
    const when = new Date(date);
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const yesterday = new Date(today);
    yesterday.setDate(today.getDate() - 1);
    const week = new Date(today);
    week.setDate(today.getDate() - 7);
    return when >= today ? "Heute" : when >= yesterday ? "Gestern" : when >= week ? "Letzte 7 Tage" : "Älter";
  }

  function reportError(error) {
    if (!session.signal.aborted && identity) notice.textContent = error.message;
  }

  function refreshHistory(append = false) {
    const turn = ++historySequence;
    const offset = append ? historyOffset : 0;
    const params = new URLSearchParams({ q: byId("chat-search").value, archived: byId("archived-chats").checked, offset });
    void api(base + "?" + params).then(result => {
      if (turn !== historySequence || !identity) return;
      const list = byId("history-list");
      if (!append) list.replaceChildren();
      const empty = byId("history-empty");
      empty.hidden = append || result.chats.length > 0;
      empty.textContent = byId("chat-search").value ? "Keine passenden Chats" :
        byId("archived-chats").checked ? "Keine archivierten Chats" : "Hier erscheinen deine Chats";
      let label = append ? list.lastElementChild?.dataset.group : "";
      for (const row of result.chats) {
        const name = group(row.updated);
        if (name !== label) {
          const header = document.createElement("p");
          header.className = "history-group";
          header.textContent = name;
          list.append(header);
          label = name;
        }
        const line = document.createElement("div");
        line.className = "chat-row";
        line.dataset.group = name;
        const link = button(row.title, () => void pick(row.id));
        if (row.id === selected) link.setAttribute("aria-current", "page");
        const menu = document.createElement("details");
        const icon = document.createElement("summary");
        icon.textContent = "⋯";
        icon.setAttribute("aria-label", "Chat-Aktionen");
        menu.append(icon,
          button("Umbenennen", async () => {
            const title = prompt("Neuer Chat-Titel", row.title)?.trim();
            if (title) await modify(row.id, {title});
          }),
          button(row.archived ? "Aus Archiv holen" : "Archivieren", () => void modify(row.id, {archived: !row.archived})),
          button("Löschen", async () => {
            if (!confirm("Diesen Chat samt Nachrichten und privaten Anhängen löschen?")) return;
            try {
              await api(base + "/" + row.id, {method:"DELETE"});
              if (row.id === selected) resetChat();
              refreshHistory();
            } catch (error) { reportError(error); }
          }));
        line.append(link, menu);
        list.append(line);
      }
      historyOffset = offset + result.chats.length;
      byId("history-more").hidden = !result.more;
    }).catch(reportError);
  }
  byId("chat-search").addEventListener("input", () => refreshHistory());
  byId("archived-chats").addEventListener("change", () => refreshHistory());
  byId("history-more").addEventListener("click", () => refreshHistory(true));

  function resetChat() {
    detailStream?.abort();
    detailSequence++;
    selected = null;
    detail = null;
    older = [];
    files = [];
    renderingSignature = "";
    requestID = "";
    input.value = "";
    input.rows = 2;
    notice.textContent = "";
    render();
  }

  async function pick(id) {
    if (sending || savingSelection) return;
    if (selected !== id) {
      resetChat();
      selected = id;
    }
    if (location.hash !== "#chat") location.hash = "#chat";
    if (mobile.matches && sidebarOpen) setSidebar(false, true);
    await refreshDetail();
    refreshHistory();
    if (!mobile.matches) input.focus();
  }

  async function create(documentPath = '') {
    const row = await api(base, jsonBody("POST", {profile: byId("chat-profile").value || Object.keys(identity.profiles)[0],
      mode: documentPath ? "knowledge" : byId("chat-mode").value || "auto", document: documentPath}));
    selected = row.id;
    location.hash = "#chat";
    return row.id;
  }

  async function modify(id, values) {
    try {
      await api(base + "/" + id, jsonBody("PATCH", values));
      if (selected === id) await refreshDetail();
      refreshHistory();
    } catch (error) {
      if (selected === id && detail?.chat) selections(identity.profiles,detail.chat);
      reportError(error);
    }
  }

  byId("new-chat").addEventListener("click", () => {
    if (sending || savingSelection) return;
    resetChat();
    selections(identity.profiles, {profile:Object.keys(identity.profiles)[0], mode:"auto"});
    refreshHistory();
    if (location.hash !== "#chat") location.hash = "#chat";
    if (mobile.matches && sidebarOpen) setSidebar(false);
    input.focus();
  });
  let savingSelection = false;
  async function saveSelection(fields) {
    if (!selected) {
      render();
      return;
    }
    savingSelection = true;
    render();
    try {
      await modify(selected, fields);
    } finally {
      savingSelection = false;
      render();
    }
  }

  for (const [id, field] of [["chat-profile", "profile"], ["chat-mode", "mode"]]) {
    byId(id).addEventListener("change", event => void saveSelection({[field]:event.target.value}));
  }

  const mobileChoices = [...byId("mobile-chat-choices").querySelectorAll("[data-chat-choice]")];
  for (const choice of mobileChoices) {
    choice.addEventListener("click", () => {
      if (choice.getAttribute("aria-pressed") === "true") return;
      const selection = choice.dataset.chatChoice;
      const assistant = byId("chat-profile");
      const mode = byId("chat-mode");
      assistant.value = Object.hasOwn(identity.profiles, selection) ? selection
        : selection === "all" ? (identity.profiles.jarvis ? "jarvis" : Object.keys(identity.profiles)[0]) : assistant.value;
      mode.value = selection === "internal" ? "knowledge" : "auto";
      void saveSelection({profile:assistant.value, mode:mode.value});
    });
  }

  let profileSignature;
  function selections(profiles, row) {
    const profile = byId("chat-profile");
    const mode = byId("chat-mode");
    const ids = Object.keys(profiles);
    const chosen = (row?.profile && profiles[row.profile] ? row.profile : null)
      || (profile.value && profiles[profile.value] ? profile.value : null) || ids[0];
    const signature = JSON.stringify(profiles);
    if (signature !== profileSignature) {
      profile.replaceChildren(...Object.entries(profiles).map(([key,value]) => choice(value.name,key)));
      profileSignature = signature;
    }
    profile.value = chosen;
    profile.hidden = ids.length === 1;
    const tauActive = (row?.profile || chosen) === "tau";
    byId("assistant-emblem").hidden = tauActive;
    for (const button of mobileChoices) {
      const profileChoice = button.dataset.chatChoice;
      button.hidden = ["jarvis", "friday", "tau"].includes(profileChoice)
        && (ids.length === 1 || !profiles[profileChoice]);
    }
    if (row) mode.value = row.mode === "knowledge" ? "knowledge" : "auto";
  }

  function inline(parent, text, sources) {
    const pattern = /(`[^`]+\x60|\*\*[^*]+\*\*|\[\d{1,6}\])/g;
    for (const part of text.split(pattern)) {
      if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
        const strong = document.createElement("strong");
        strong.textContent = part.slice(2,-2);
        parent.append(strong);
      } else if (part.startsWith(String.fromCharCode(96)) && part.endsWith(String.fromCharCode(96)) && part.length > 2) {
        const code = document.createElement("code");
        code.textContent = part.slice(1,-1);
        parent.append(code);
      } else if (sources.has(part)) {
        const source = sources.get(part);
        parent.append(button(part, () => { source.open = true; source.scrollIntoView({block:"nearest"}); }, "Quelle " + part));
      } else parent.append(document.createTextNode(part));
    }
  }

  function markdown(text, sources) {
    const result = document.createDocumentFragment();
    const lines = text.split("\n");
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i], fence = String.fromCharCode(96).repeat(3);
      if (line.startsWith(fence)) {
        const code = [];
        while (++i < lines.length && !lines[i].startsWith(fence)) code.push(lines[i]);
        const pre = document.createElement("pre");
        pre.textContent = code.join("\n");
        result.append(pre);
      } else if (line.includes("|") && /^\s*\|?[\s|:-]+$/.test(lines[i+1] || "") && /-{2}/.test(lines[i+1] || "")) {
        const table = document.createElement("table");
        const addRow = (row, kind) => {
          const tr = document.createElement("tr");
          for (const field of row.trim().replace(/^\||\|$/g,"").split("|").slice(0,12)) {
            const cell = document.createElement(kind);
            inline(cell,field.trim(),sources);
            tr.append(cell);
          }
          table.append(tr);
        };
        addRow(line,"th");
        i++;
        while (lines[i+1]?.includes("|")) addRow(lines[++i],"td");
        result.append(table);
      } else if (/^\s*(?:[-*]|\d+\.) /.test(line)) {
        const list = document.createElement(/^\s*\d+\./.test(line) ? "ol" : "ul");
        do {
          const item = document.createElement("li");
          inline(item,lines[i].replace(/^\s*(?:[-*]|\d+\.) /,""),sources);
          list.append(item);
        } while (/^\s*(?:[-*]|\d+\.) /.test(lines[i+1] || "") && ++i);
        result.append(list);
      } else if (line.trim()) {
        const title = line.match(/^#{1,6}\s+/);
        const element = document.createElement(title ? "h3" : "p");
        inline(element,title ? line.slice(title[0].length) : line,sources);
        result.append(element);
      }
    }
    return result;
  }

  function sourceDetails(rows) {
    const sourceGroup = document.createElement("div");
    sourceGroup.className = "message-sources";
    const sources = new Map();
    for (const [index, source] of rows.entries()) {
      const details = document.createElement("details");
      const heading = document.createElement("summary");
      const id = "[" + (source.id ?? index+1) + "]";
      const where = /^\d{4}-\d{2}-\d{2}T/.test(source.location || "") ? chatComponents.stamp(source.location) : source.location;
      heading.textContent = id + " " + source.title + (where ? " · " + where : "");
      const text = document.createElement("p");
      text.textContent = source.excerpt;
      details.append(heading,text);
      if (source.url) {
        const link = chatComponents.urlLink(source.url,"Originalquelle");
        if (link) details.append(link);
      }
      if (source.path) {
        const path = document.createElement("small");
        path.className = "source-path";
        path.textContent = source.path;
        if (source.path.startsWith("obsidian-") && source.path.toLowerCase().endsWith(".md")) {
          details.append(button("Notizvorschau",()=>void window.obsidian.preview(source.path)));
        }
        details.append(path);
      }
      sourceGroup.append(details);
      sources.set(id,details);
    }
    return {sourceGroup, sources};
  }

  function renderMessage(row, last) {
    const chat = selected;
    const item = document.createElement("article");
    item.className = "bubble " + row.role;
    const content = document.createElement("div");
    content.className = "bubble-content";
    if (row.role === "assistant" && detail?.chat.profile === "tau") {
      item.classList.add("tau-message");
      const avatar = document.createElementNS("http://www.w3.org/2000/svg", "svg");
      avatar.setAttribute("class", "tau-message-avatar");
      avatar.setAttribute("viewBox", "0 0 24 24");
      avatar.setAttribute("aria-hidden", "true");
      const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
      use.setAttribute("href", "#i-tau");
      avatar.append(use);
      item.append(avatar);
    }
    item.hidden = row.role === "assistant" && row.state === "running" && !row.body && !row.components?.length;
    const footer = document.createElement("div");
    footer.className = "bubble-controls";
    const {sourceGroup, sources} = sourceDetails(row.sources || []);
    if (row.role === "user") {
      const text = document.createElement("p");
      text.textContent = row.body;
      content.append(text);
    } else if (row.components?.length) {
      if (row.component_intro) content.append(markdown(row.component_intro,sources));
      const blocks = document.createElement("div");
      blocks.className = "rich-response";
      row.components.forEach((block,index) => blocks.append(chatComponents.render(block,{
        chat, message:row.id, index, internal:detail?.chat.mode === "knowledge",
        markdown:text => markdown(text,sources),
      })));
      content.append(blocks);
    } else if (row.body) content.append(markdown(row.body,sources));
    for (const file of row.attachments) {
      const label = document.createElement("p");
      label.className = "sent-file";
      label.textContent = file.name + " · " + (file.kind === "private" ? "Nur für diesen Chat" : "Wissensdatenbank");
      content.append(label);
    }
    if (row.route) {
      const route = document.createElement("span");
      route.textContent = routeLabel(row.route);
      footer.append(route);
    }
    if (status[row.state] && !(row.role === "assistant" && row.state === "acting")) {
      footer.append(document.createTextNode(row.error || status[row.state]));
    }
    if (row.state === "done" && row.role === "assistant") footer.append(button("Kopieren", async () => {
      try { await navigator.clipboard.writeText(row.body); }
      catch { notice.textContent = "Kopieren ist über diese Verbindung nicht verfügbar."; }
    }));
    if (last && row.role === "assistant" && ["done","failed","interrupted","cancelled"].includes(row.state) &&
      !["ha_native","ha_action","automation","agentic"].includes(row.route)) {
      footer.append(button("Erneut versuchen", () => void messageAction(chat,row.id,"retry")));
    }
    if (row.state === "confirmation" && detail?.chat.mode !== "knowledge") {
      if (row.action?.native && identity?.auth_method !== "home_assistant") {
        footer.append(document.createTextNode("In Home Assistant öffnen, um zu bestätigen."));
      } else footer.append(button("Bestätigen", () => void messageAction(chat,row.id,"confirm")));
    }
    if (row.job) content.append(jobDetails(row.job));
    if (sources.size) content.append(sourceGroup);
    item.append(content);
    item.append(footer);
    return item;
  }

  function jobDetails(id) {
    const details = document.createElement("details");
    const title = document.createElement("summary");
    title.textContent = "Hintergrundauftrag";
    const text = document.createElement("div");
    text.setAttribute("role", "status");
    let timer;
    const stop = button("Auftrag abbrechen", async () => {
      try {
        await api("intelligence/jobs/" + id + "/cancel", jsonBody("POST", {}));
        await refresh();
      } catch (error) { text.textContent = error.message; }
    });
    stop.hidden = true;
    const refresh = async () => {
      clearTimeout(timer);
      if (!details.open || !details.isConnected) return;
      try {
        const job = await api("intelligence/jobs/" + id);
        const running = ["queued", "running"].includes(job.state);
        stop.hidden = !running;
        const summary = {queued:"Wartet", running:"In Arbeit", done:"Abgeschlossen", failed:"Fehlgeschlagen", cancelled:"Abgebrochen"};
        const result = job.outcome || {};
        text.replaceChildren(document.createTextNode(summary[job.state] +
          (result.error || result.failure ? " · " + (result.error || result.failure) : "")));
        if (result.text) {
          const {sourceGroup, sources} = sourceDetails(result.sources || []);
          text.append(markdown(result.text, sources));
          if (sources.size) text.append(sourceGroup);
        }
        if (running) timer = setTimeout(refresh, 2000);
      } catch (error) { text.textContent = error.message; }
    };
    details.append(title, text, stop);
    details.addEventListener("toggle", refresh);
    return details;
  }

  async function loadMemory() {
    const list = byId("memory-list");
    const status = byId("memory-status");
    const scope = byId("memory-scope").value;
    const session = identity;
    for (const option of byId("memory-scope").options) {
      if (["jarvis", "friday", "tau"].includes(option.value)) option.hidden = !session?.profiles?.[option.value];
    }
    try {
      const {memories} = await api("intelligence/memory?profile=" + (session?.profiles?.[scope] ? scope : Object.keys(session?.profiles || {})[0]));
      if (identity !== session || byId("memory-scope").value !== scope) return;
      list.replaceChildren(...memories.filter(item => item.scope === scope).map(item => {
        const row = document.createElement("li");
        row.textContent = item.name + " · " + item.value + " ";
        row.append(button("Bearbeiten", () => {
          byId("memory-name").value = item.name;
          byId("memory-value").value = item.value;
          byId("memory-value").focus();
        }), button("Löschen", async () => {
          try {
            await api("intelligence/memory/remove", jsonBody("POST", {scope:item.scope, name:item.name}));
            await loadMemory();
          } catch (error) { status.textContent = error.message; }
        }));
        return row;
      }));
      status.textContent = list.childElementCount ? "" : "Keine Erinnerungen in diesem Bereich.";
    } catch (error) { if (identity === session) status.textContent = error.message; }
  }

  byId("memory-panel").addEventListener("toggle", () => {
    if (byId("memory-panel").open) void loadMemory();
  });
  byId("memory-scope").addEventListener("change", loadMemory);
  byId("memory-form").addEventListener("submit", async event => {
    event.preventDefault();
    try {
      await api("intelligence/memory", jsonBody("PUT", {name:byId("memory-name").value.trim(),
        value:byId("memory-value").value.trim(), scope:byId("memory-scope").value}));
      byId("memory-name").value = "";
      byId("memory-value").value = "";
      await loadMemory();
    } catch (error) { byId("memory-status").textContent = error.message; }
  });

  function render() {
    const messages = [...older,...(detail?.messages || [])];
    const active = messages.at(-1);
    const live = active?.state === "running";
    const acting = messages.some(message => message.state === "acting");
    let visualState = live ? "thinking" : active?.state === "acting" ? "tool"
      : active?.state === "failed" ? "error" : active?.state === "done" ? "ready" : "standby";
    if (Date.now() < tauFeedbackUntil) visualState = tauFeedbackState;
    const visualLabel = {standby:"Bereit",thinking:"Denkt nach",tool:"Werkzeug wird ausgeführt",ready:"Antwort bereit",error:"Fehler"}[visualState];
    const stage = byId("tau-stage-visual");
    stage.dataset.state = visualState;
    const tauLabel = visualState === "knowledge-loss" ? "Wissensverlust" : visualState === "knowledge-received" ? "Neue Daten empfangen" : visualLabel;
    byId("tau-stage-art").setAttribute("aria-label", "TAU visuelle Anzeige: " + tauLabel);
    byId("tau-view-status").textContent = "TAU · " + tauLabel;
    updateTitle();
    input.placeholder = detail?.chat.document ? "Frage zu " + detail.chat.document : "Schreib eine Nachricht …";
    byId("chat-empty").hidden = messages.length > 0;
    byId("chat-stop").hidden = !live;
    byId("chat-older").hidden = !(detail?.more || older.length);
    const legacyProfile = !!detail?.chat && !identity?.profiles?.[detail.chat.profile];
    const blocked = live || sending || acting || savingSelection || !!detail?.chat.archived || !identity?.chat_available || legacyProfile;
    byId("chat-send").disabled = blocked;
    byId("chat-mode").disabled = blocked;
    byId("chat-profile").disabled = blocked;
    notice.textContent = legacyProfile ? "Dieser historische Chat gehört zu einem in DEV deaktivierten Profil und ist schreibgeschützt. Starte einen neuen TAU-Chat; der Verlauf bleibt erhalten." : "";
    const chatChoice = byId("chat-mode").value === "knowledge" ? "internal"
      : byId("chat-profile").value === "friday" ? "friday" : "all";
    for (const choice of mobileChoices) {
      choice.disabled = blocked;
      choice.setAttribute("aria-pressed", String(chatChoice === choice.dataset.chatChoice));
    }
    const signature = JSON.stringify([detail?.chat.mode, messages]);
    if (renderingSignature !== signature) {
      const following = scroll.scrollHeight - scroll.scrollTop - scroll.clientHeight < 90;
      const target = byId("chat-messages");
      let cursor = target.firstElementChild;
      const activeIds = new Set();
      for (const [index,row] of messages.entries()) {
        const last = index===messages.length-1;
        const key = JSON.stringify([selected,detail?.chat.mode,row,last]);
        let saved = messageNodes.get(row.id);
        if (saved?.key !== key) {
          saved = {key,element:renderMessage(row,last)};
          messageNodes.set(row.id,saved);
        }
        if (saved.element !== cursor) target.insertBefore(saved.element,cursor);
        cursor = saved.element.nextElementSibling;
        activeIds.add(row.id);
      }
      while (cursor) {
        const next = cursor.nextElementSibling;
        cursor.remove();
        cursor = next;
      }
      for (const key of messageNodes.keys()) if (!activeIds.has(key)) messageNodes.delete(key);
      renderingSignature = signature;
      if (following) scroll.scrollTop = scroll.scrollHeight;
    }
    renderDrafts();
  }

  async function watchAnswer(chat, message, controller, signal, retries = 2) {
    const path = base + "/" + chat + "/messages/" + message.id + "/events";
    try {
      const response = await fetch(new URL("./api/v1/" + path, document.baseURI), {
        headers:{ ...uiHeaders(), Accept:"text/event-stream" }, signal,
      });
      if (!response.ok || !response.body || !response.headers.get("Content-Type")?.startsWith("text/event-stream")) {
        throw new Error("Der Antwortstream ist nicht erreichbar.");
      }
      const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
      let pending = "";
      try {
        for (;;) {
          const {value, done} = await reader.read();
          if (signal.aborted || detailStream !== controller) return;
          if (done) throw new Error("Die Verbindung zur laufenden Antwort wurde unterbrochen.");
          pending += value;
          let boundary;
          while ((boundary = pending.indexOf("\n\n")) !== -1) {
            const [event,data] = pending.slice(0,boundary).split("\n");
            pending = pending.slice(boundary+2);
            if (event === "event: done") {
              void refreshDetail();
              return;
            }
            if (event === "event: update" && data?.startsWith("data: ")) {
              const {text} = JSON.parse(data.slice(6));
              if (typeof text === "string" && message.body !== text) {
                message.body = text;
                render();
              }
            }
          }
          if (pending.length > 200000) throw new Error("Der Antwortstream ist ungültig.");
        }
      } finally {
        void reader.cancel().catch(() => {});
      }
    } catch (error) {
      if (!controller.signal.aborted && !session.signal.aborted) {
        if (retries && !signal.aborted) {
          await watchAnswer(chat,message,controller,signal,retries-1);
          return;
        }
        reportError(error);
        void refreshDetail(false);
      }
    }
  }

  async function refreshDetail(watch = true) {
    detailStream?.abort();
    if (!selected || !identity || currentPage !== "chat") return;
    const id = selected, turn = ++detailSequence;
    try {
      const value = await api(base + "/" + id);
      if (turn !== detailSequence || id !== selected || currentPage !== "chat") return;
      detail = value;
      selections(identity.profiles,detail.chat);
      render();
      const active = detail.messages.at(-1);
      if (watch && active?.state === "running") {
        detailStream = new AbortController();
        const signal = AbortSignal.any([detailStream.signal,session.signal,AbortSignal.timeout(620000)]);
        void watchAnswer(id,active,detailStream,signal);
      }
    } catch (error) { reportError(error); }
  }

  byId("chat-older").addEventListener("click",async () => {
    if (!selected || !detail) return;
    try {
      const original = scroll.scrollHeight;
      const value = await api(base + "/" + selected + "?offset=" + (detail.messages.length + older.length));
      older = [...value.messages,...older];
      byId("chat-older").disabled = !value.more;
      render();
      scroll.scrollTop += scroll.scrollHeight - original;
    } catch (error) { reportError(error); }
  });

  async function messageAction(chat,id,action) {
    try {
      await api(base+"/"+chat+"/messages/"+id+"/"+action,action==="confirm" ? {
        ...jsonBody("POST",{confirmed:true}),timeout:50000
      } : {method:"POST"});
      await refreshDetail();
    } catch (error) { reportError(error); }
  }
  byId("chat-stop").addEventListener("click", () => {
    const item = detail?.messages.at(-1);
    if (item) void messageAction(selected,item.id,"cancel");
  });

  function renderDrafts() {
    const container = byId("chat-files");
    container.replaceChildren();
    for (const entry of files) {
      const card = document.createElement("div");
      card.className = "file-card";
      const caption = document.createElement("span");
      caption.textContent = entry.file.name + " · " + Math.ceil(entry.file.size/1024) + " KiB";
      const scope = document.createElement("select");
      scope.setAttribute("aria-label","Ablage für " + entry.file.name);
      scope.append(choice("Nur für diesen Chat","private"));
      if (identity?.role === "admin") scope.append(choice("In Wissensdatenbank speichern","global"));
      scope.value = entry.kind;
      scope.disabled = sending || !!entry.saved;
      scope.addEventListener("change", () => { entry.kind = scope.value; });
      card.append(caption,scope,button("Entfernen",async () => {
        if (sending) return;
        try {
          if (entry.saved) await api(base+"/"+selected+"/attachments/"+entry.saved.id,{method:"DELETE"});
          files = files.filter(file => file !== entry);
          requestID = "";
          renderDrafts();
        } catch (error) { reportError(error); }
      }));
      if (entry.progress) card.append(document.createTextNode(entry.progress));
      container.append(card);
    }
  }

  function canAttach() {
    if (byId("chat-mode").value !== "knowledge") return true;
    notice.textContent = "Für neue Anhänge den Wissensmodus Alle wählen.";
    return false;
  }

  function addFiles(list) {
    if (sending || !canAttach()) return;
    for (const file of list) {
      if (files.length >= 4) { notice.textContent = "Bis zu vier Anhänge pro Nachricht."; break; }
      if (!/\.(pdf|md|txt|docx|xlsx|csv|tsv|png|jpe?g|tiff?)$/i.test(file.name) || !file.size) {
        notice.textContent = file.name + " hat kein unterstütztes Dateiformat.";
      } else files.push({file,kind:"private"});
    }
    requestID = "";
    renderDrafts();
  }
  byId("attach-button").addEventListener("click", () => { if (canAttach()) byId("chat-picker").click(); });
  byId("chat-picker").addEventListener("change",event => { addFiles(event.target.files); event.target.value = ""; });
  const chatArea = byId("chat");
  chatArea.addEventListener("dragover",event => {
    if (event.dataTransfer.types.includes("Files")) { event.preventDefault(); byId("chat-drop").hidden=false; }
  });
  chatArea.addEventListener("dragleave",event => {
    if (!chatArea.contains(event.relatedTarget)) byId("chat-drop").hidden=true;
  });
  chatArea.addEventListener("drop",event => {
    event.preventDefault();
    byId("chat-drop").hidden=true;
    addFiles(event.dataTransfer.files);
  });

  function upload(entry,chat) {
    const route = base+"/"+chat+"/attachments/"+encodeURIComponent(entry.file.name)+"?kind="+entry.kind;
    return new Promise((resolve,reject) => {
      const xhr = new XMLHttpRequest();
      xhr.open("PUT",new URL("./api/v1/"+route,document.baseURI));
      for (const [key,value] of Object.entries(uiHeaders())) xhr.setRequestHeader(key,value);
      xhr.setRequestHeader("Content-Type","application/octet-stream");
      xhr.responseType = "json";
      xhr.timeout = 310000;
      const signal = session.signal;
      const abort = () => xhr.abort();
      signal.addEventListener("abort",abort,{once:true});
      xhr.onloadend = () => signal.removeEventListener("abort",abort);
      xhr.upload.onprogress = event => {
        entry.progress = event.lengthComputable ? "Upload " + Math.floor(event.loaded/event.total*100) + " %" : "Upload läuft …";
        renderDrafts();
      };
      xhr.upload.onload = () => { entry.progress="Wird verarbeitet …"; renderDrafts(); };
      xhr.onload = () => xhr.status===201 ? resolve(xhr.response) : reject(new Error(xhr.response?.error?.message || "Upload fehlgeschlagen."));
      xhr.onerror = xhr.ontimeout = xhr.onabort = () => reject(new Error("Upload unterbrochen."));
      xhr.send(entry.file);
    });
  }

  function freshRequestID() {
    const id = crypto.getRandomValues(new Uint8Array(16));
    id[6] = (id[6] & 15) | 64;
    id[8] = (id[8] & 63) | 128;
    return Array.from(id,value => value.toString(16).padStart(2,"0")).join("");
  }

  byId("composer").addEventListener("submit",async event => {
    event.preventDefault();
    if (byId("chat-send").disabled) return;
    const text = input.value.trim();
    if (!text && !files.length || files.length && !canAttach()) return;
    sending = true;
    notice.textContent = "";
    render();
    try {
      const id = selected || await create();
      for (const entry of files) {
        if (!entry.saved) entry.saved = await upload(entry,id);
        entry.progress = entry.kind === "private" ? "Gelesen" : "Zur Indexierung vorgemerkt";
      }
      requestID ||= freshRequestID();
      await api(base+"/"+id+"/messages",jsonBody("POST",{request_id:requestID,text,attachments:files.map(entry=>entry.saved.id),
        timezone:Intl.DateTimeFormat().resolvedOptions().timeZone || "Europe/Berlin"}));
      input.value = "";
      input.rows = 2;
      requestID = "";
      files = [];
      await refreshDetail();
      refreshHistory();
    } catch (error) { reportError(error); }
    finally { sending=false; render(); }
  });
  input.addEventListener("input", () => {
    requestID = "";
    input.rows = Math.min(7,Math.max(2,input.value.split("\n").length + Math.floor(input.value.length/92)));
  });
  input.addEventListener("keydown",event => {
    if (event.key==="Enter" && !event.shiftKey && !event.isComposing && !mobile.matches) {
      event.preventDefault();
      byId("composer").requestSubmit();
    }
  });

  function applyProfileDraft() {
    const id = byId("routing-profile").value;
    if (!settingsDraft?.profiles[id]) return;
    const profile = settingsDraft.profiles[id];
    for (const field of ["name","description","instruction","model","language"]) {
      profile[field] = byId("profile-"+field).value;
    }
    profile.tools = [...byId("profile-tools").querySelectorAll("input:checked")].map(input => input.value);
  }

  function loadProfile(id) {
    byId("routing-profile").value = id;
    const profile = settingsDraft.profiles[id];
    for (const field of ["name","description","instruction","model","language"]) {
      byId("profile-"+field).value = profile[field];
    }
    byId("profile-tools").replaceChildren(...Object.entries(tools).filter(([key])=>key!=="auto").map(([key,label])=>{
      const entry = document.createElement("label");
      entry.className="check";
      const input = document.createElement("input");
      input.type="checkbox"; input.value=key; input.checked=profile.tools.includes(key);
      entry.append(input,document.createTextNode(label));
      return entry;
    }));
  }
  byId("routing-profile").addEventListener("change",event => {
    const next=event.target.value;
    event.target.value=event.target.dataset.active;
    applyProfileDraft();
    loadProfile(next);
    event.target.dataset.active=next;
  });

  const toggles = ["engine_enabled","streaming","speech_optimization","fast_path","diagnostics"];
  const timingLabels = { routing:"Routing", chat_storage:"Chat-Speicher", data_query:"Datenabfrage", home:"Home Assistant",
    rag:"RAG", embedding:"Embedding", tool_selection:"Werkzeugauswahl", tool_execution:"Werkzeuge", synthesis:"Antwort", first_llm_text:"Erster Modelltext",
    first_spoken_sentence:"Erster Sprechsatz", total:"Gesamt" };

  async function loadAdmin() {
    try {
      const data = await api("admin/intelligence");
      if (identity?.role !== "admin") return;
      settingsDraft=data.policy;
      byId("routing-turns").value=data.policy.turns;
      byId("routing-timeout").value=data.policy.timeout;
      byId("routing-generation-timeout").value=data.policy.generation_timeout;
      byId("routing-chat-timeout").value=data.policy.chat_timeout;
      byId("routing-speech-length").value=data.policy.speech_length;
      byId("routing-keep-alive").value=data.policy.ollama_keep_alive;
      for (const key of toggles) byId("routing-"+key).checked=data.policy[key];
      byId("routing-entities").value=Object.entries(data.policy.entities).map(([a,e])=>a+" = "+e).join("\n");
      byId("routing-actions").value=data.policy.actions.join("\n");
      byId("routing-protected-home").value=data.policy.protected_home_entities.join("\n");
      const home = data.home;
      byId("routing-home-status").textContent = home.status === "available"
        ? [home.available+" verfügbar",home.exposed+" für Assist sichtbar",new Date(home.updated).toLocaleString("de-AT"),
           home.areas?.join(", "),home.floors?.join(", "),home.domains?.join(", ")].filter(Boolean).join(" · ")
        : home.status === "disabled" ? "Home Assistant ist als Dienst deaktiviert."
        : "Die native Geräteanbindung ist nicht erreichbar. Prüfe die Custom Integration, URL und das HA-Token.";
      byId("routing-webhook").value=data.policy.automation_path;
      byId("routing-profile").replaceChildren(...Object.entries(data.policy.profiles).map(([id,p])=>choice(p.name,id)));
      const activeProfile = Object.keys(data.policy.profiles)[0];
      loadProfile(activeProfile);
      byId("routing-profile").dataset.active=activeProfile;
      byId("route-availability").textContent=Object.entries(data.modes).map(([id,on])=>modes[id]+(on?" ✓":" · aus")).join(" · ");
      byId("routing-recent").replaceChildren(...data.recent.map(row=>{
        const li=document.createElement("li");
        li.textContent=[routeLabel(row.route) || "Anfrage",status[row.state] || row.state,
          new Date(row.created).toLocaleString("de-AT"),
          ...Object.entries(timingLabels).filter(([key])=>key in row.timings)
            .map(([key,label])=>label+" "+bytes.format(row.timings[key])+" ms")].join(" · ");
        return li;
      }));
    } catch (error) { byId("routing-message").textContent=error.message; }
  }
  byId("routing-form").addEventListener("submit",async event=>{
    event.preventDefault();
    if (!settingsDraft) return;
    try {
      applyProfileDraft();
      settingsDraft.turns=Number(byId("routing-turns").value);
      settingsDraft.timeout=Number(byId("routing-timeout").value);
      settingsDraft.generation_timeout=Number(byId("routing-generation-timeout").value);
      settingsDraft.chat_timeout=Number(byId("routing-chat-timeout").value);
      settingsDraft.speech_length=Number(byId("routing-speech-length").value);
      settingsDraft.ollama_keep_alive=Number(byId("routing-keep-alive").value);
      for (const key of toggles) settingsDraft[key]=byId("routing-"+key).checked;
      settingsDraft.entities=Object.fromEntries(byId("routing-entities").value.split("\n").filter(line=>line.trim()).map(line=>{
        const parts=line.split("=");
        if (parts.length!==2) throw new Error("Entitäten als Alias = Entität eintragen.");
        return parts.map(part=>part.trim());
      }));
      settingsDraft.protected_home_entities=byId("routing-protected-home").value.split("\n").map(v=>v.trim()).filter(Boolean);
      settingsDraft.automation_path=byId("routing-webhook").value.trim();
      await api("admin/intelligence",jsonBody("PUT",settingsDraft));
      identity=await api("intelligence/session");
      selections(identity.profiles,detail?.chat);
      byId("routing-message").textContent="Gespeichert.";
    } catch (error) { byId("routing-message").textContent=error.message; }
  });

  byId("route-test").addEventListener("submit",async event => {
    event.preventDefault();
    try {
      const {route,routes} = await api("admin/intelligence/test-routing",jsonBody("POST",{text:byId("route-test-text").value}));
      byId("route-test-result").textContent = routes?.[0] === "probe" ? "Interne Treffer prüfen, sonst Allgemeine KI" :
        routes?.length > 1 ? routes.map(routeLabel).join(" + ") : routeLabel(route);
    } catch (error) { byId("route-test-result").textContent = error.message; }
  });

  const tauEmotions = {neutral:"Neutral",curious:"Neugierig",satisfied:"Zufrieden",motivated:"Motiviert",focused:"Konzentriert",
    uncertain:"Unsicher",disappointed:"Enttäuscht",concerned:"Besorgt",loss_signal:"Negatives Verlustsignal",recovery:"Erholung"};
  const tauEvents = {knowledge_granted:"Wissen gewährt",knowledge_deleted:"Belohnungswissen entfernt",autonomy_paused:"Autonomie pausiert",
    autonomy_resumed:"Autonomie fortgesetzt",dream_mode_changed:"Dream Mode geändert"};
  let tauLoadSequence = 0;

  function tauLine(parent, tag, text, css = "") {
    const node = document.createElement(tag);
    if (css) node.className = css;
    node.textContent = text;
    parent.append(node);
    return node;
  }

  function tauDate(value) {
    if (!value) return "—";
    const date = new Date(value);
    return Number.isNaN(date.valueOf()) ? "—" : new Intl.DateTimeFormat("de-DE", {dateStyle:"medium",timeStyle:"short"}).format(date);
  }

  function tauRequestId() {
    return globalThis.crypto?.randomUUID?.() || "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/g, bit => {
      const value = Math.floor(Math.random() * 16);
      return (bit === "x" ? value : (value & 3) | 8).toString(16);
    });
  }

  function renderTauKnowledge(entries) {
    const list = byId("tau-knowledge-list");
    list.replaceChildren();
    if (!entries.length) { tauLine(list,"li","Keine passenden Belohnungswissen-Einträge."); return; }
    for (const entry of entries) {
      const item = tauLine(list,"li","");
      tauLine(item,"strong",`${entry.title} · ${entry.category}`);
      tauLine(item,"small",`Erstellt ${tauDate(entry.created_at)} · Quelle ${entry.source || "unbekannt"}`);
      const details = document.createElement("details");
      const summary = tauLine(details,"summary","Inhalt anzeigen");
      summary.setAttribute("aria-label",`Inhalt von ${entry.title} anzeigen`);
      tauLine(details,"p",entry.content);
      item.append(details);
      const remove = button("Wissen entfernen", async () => {
        const ok = window.confirm(`„${entry.title}“ dauerhaft aus dem Belohnungswissen entfernen? Geschützte Erinnerungen werden nicht verändert.`);
        if (!ok) return;
        const reason = window.prompt("Grund für die Entfernung (wird im Löschprotokoll gespeichert):", "Vom Benutzer angefordert");
        if (!reason?.trim()) return;
        try {
          const result = await api("admin/tau/knowledge/delete",jsonBody("POST",{
            memory_id:entry.id,request_id:tauRequestId(),reason:reason.trim(),confirmed:true,
          }));
          if (!result.deleted || !result.verified) throw new Error("Der Eintrag konnte nicht physisch entfernt und überprüft werden.");
          await loadTauAdmin();
          byId("tau-admin-status").textContent = "Belohnungswissen physisch entfernt; der content-freie Tombstone schützt vor Wiederherstellung aus einem älteren Backup.";
        } catch (error) { byId("tau-admin-status").textContent = error.message; }
      });
      item.append(remove);
    }
  }

  function renderTauEvents(events) {
    const list = byId("tau-events-list");
    list.replaceChildren();
    if (!events.length) { tauLine(list,"li","Noch keine TAU-Ereignisse protokolliert."); return; }
    for (const row of events) {
      const item = tauLine(list,"li","");
      tauLine(item,"strong",`${tauEvents[row.event_type] || row.event_type} · ${tauDate(row.created_at)}`);
      if (row.payload && Object.keys(row.payload).length) tauLine(item,"small",JSON.stringify(row.payload));
    }
  }

  function renderTauJobs(jobs) {
    const list = byId("tau-jobs-list");
    list.replaceChildren();
    const active = jobs.filter(job => ["queued","running","pending"].includes(job.state));
    if (!active.length) { tauLine(list,"li","Keine aktiven Hintergrundaufgaben."); return; }
    for (const job of active) {
      const item = tauLine(list,"li","");
      tauLine(item,"strong",`${job.kind || job.task_class || "Hintergrundauftrag"} · ${job.state}`);
      tauLine(item,"small",`Priorität ${job.priority ?? "—"} · Aktualisiert ${tauDate(job.updated_at || job.created_at)}`);
      const cancel = button("Aufgabe abbrechen", async () => {
        try { await api(`intelligence/jobs/${encodeURIComponent(job.id)}/cancel`,jsonBody("POST",{})); await loadTauAdmin(); }
        catch (error) { byId("tau-admin-status").textContent = error.message; }
      });
      item.append(cancel);
    }
  }

  async function loadTauAdmin() {
    const attempt = ++tauLoadSequence;
    byId("tau-admin-status").textContent = "TAU-Zustand wird geladen …";
    try {
      const query = new URLSearchParams({query:byId("tau-search").value.trim()});
      const [state,knowledge,events,jobs] = await Promise.all([
        api("admin/tau/state"),api(`admin/tau/knowledge?${query}`),api("admin/tau/events?limit=30"),api("intelligence/jobs"),
      ]);
      if (attempt !== tauLoadSequence || currentPage !== "tau") return;
      byId("tau-emotion").textContent = tauEmotions[state.emotion] || state.emotion || "Unbekannt";
      byId("tau-motivation").textContent = Object.entries(state.motivation || {}).map(([key,value])=>`${key}: ${value}`).join(" · ") || "Keine Zähler";
      byId("tau-memory-count").textContent = String(state.memory_count ?? knowledge.entries.length);
      byId("tau-updated").textContent = tauDate(state.updated_at);
      byId("tau-autonomy-paused").checked = Boolean(state.autonomy_paused);
      byId("tau-dream-enabled").checked = Boolean(state.dream_enabled);
      renderTauKnowledge(knowledge.entries || []);
      renderTauEvents(events.events || []);
      renderTauJobs(jobs.jobs || []);
      byId("tau-admin-status").textContent = "Zustand und Listen stammen aus dem TRC-AI-Backend.";
      try {
        const system = await api("system/status");
        if (attempt !== tauLoadSequence) return;
        const r = system.resources;
        const gib = value => value == null ? "Unbekannt" : `${(value/1024**3).toFixed(1)} GiB`;
        byId("tau-cpu").textContent = r.visible_cpu_count ?? "Unbekannt";
        byId("tau-load").textContent = r.system_load_1m ?? "Unbekannt";
        byId("tau-ram").textContent = `${gib(r.system_memory_available_bytes)} frei / ${gib(r.system_memory_total_bytes)}`;
        byId("tau-disk").textContent = `${gib(r.data_disk_free_bytes)} frei / ${gib(r.data_disk_total_bytes)}`;
      } catch {
        for (const id of ["tau-cpu","tau-load","tau-ram","tau-disk"]) byId(id).textContent = "Messwert nicht verfügbar";
      }
    } catch (error) {
      if (attempt === tauLoadSequence) byId("tau-admin-status").textContent = error.message;
    }
  }

  byId("tau-refresh").addEventListener("click",()=>void loadTauAdmin());
  byId("tau-search").addEventListener("search",()=>void loadTauAdmin());
  byId("tau-search").addEventListener("keydown",event=>{ if(event.key==="Enter"){event.preventDefault();void loadTauAdmin();} });
  byId("tau-control-form").addEventListener("submit",async event=>{
    event.preventDefault();
    const button = event.submitter;
    button.disabled = true;
    try {
      await api("admin/tau/control",jsonBody("PUT",{
        paused:byId("tau-autonomy-paused").checked,dream_enabled:byId("tau-dream-enabled").checked,
      }));
      await loadTauAdmin();
      byId("tau-admin-status").textContent = "Steuerflags gespeichert; ein Hintergrund-Worker wertet sie in diesem Build noch nicht aus.";
    } catch (error) { byId("tau-admin-status").textContent = error.message; }
    finally { button.disabled = false; }
  });
  byId("tau-grant-form").addEventListener("submit",async event=>{
    event.preventDefault();
    const button = event.submitter;
    button.disabled = true;
    try {
      await api("admin/tau/knowledge",jsonBody("POST",{
        category:byId("tau-category").value.trim(),title:byId("tau-entry-title").value.trim(),content:byId("tau-content").value.trim(),
      }));
      byId("tau-entry-title").value = "";
      byId("tau-content").value = "";
      await loadTauAdmin();
      byId("tau-admin-status").textContent = "Belohnungswissen gespeichert und durchsuchbar. Die automatische Nutzung im Antwortkontext ist noch nicht integriert.";
    } catch (error) { byId("tau-admin-status").textContent = error.message; }
    finally { button.disabled = false; }
  });

  window.intelligence = {
    login(value) {
      identity=value;
      tauEventCursor = "";
      tauEventInitialized = false;
      void streamTauFeedback();
      restoreSidebar();
      fitViewport();
      selections(value.profiles, {profile:Object.keys(value.profiles)[0],mode:"auto"});
      refreshHistory();
      render();
    },
    logout() {
      chatComponents.clear();
      identity=null; historySequence++; resetChat();
      byId("memory-panel").open=false;
      byId("memory-form").reset();
      byId("memory-list").replaceChildren();
      byId("memory-status").textContent="";
      document.body.classList.remove("admin-active");
      setSidebar(false);
      byId("history-list").replaceChildren();
      byId("administration").open=false;
      byId("routing-form").reset();
      byId("routing-recent").replaceChildren();
      byId("routing-message").textContent="";
      settingsDraft=null;
    },
    async fromDocument(path) {
      if (sending || savingSelection) return;
      resetChat();
      try { await pick(await create(path)); } catch (error) { reportError(error); }
    },
    navigate(page) {
      const changed = currentPage !== page;
      currentPage=page;
      document.body.classList.toggle("chat-active",page==="chat");
      const admin = ["uebersicht","betrieb","routing","netzwerk","system","backup","tau"].includes(page);
      document.body.classList.toggle("admin-active", admin);
      if (admin) byId("administration").open=true;
      if (changed) setSidebar(sidebarOpen && !mobile.matches);
      byId("new-chat").hidden = page !== "chat";
      byId("back-to-chat").hidden = page === "chat";
      if (changed) {
        byId("workspace").scrollTop = 0;
        if (mobile.matches && sidebarOpen) setSidebar(false);
      }
      updateTitle();
      if (page==="chat") void refreshDetail();
      else detailStream?.abort();
      if (page==="routing" && identity?.role==="admin") void loadAdmin();
    },
    loadTauAdmin,
  };
})();
