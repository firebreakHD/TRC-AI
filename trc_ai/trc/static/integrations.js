/* One catalog entry per integration. Existing service records remain the source of truth. */
(() => {
  const groups = [
    {title:"Arbeitsumgebung", entries:[
      ["obsidian","Obsidian","Vaults, LiveSync und Wissensfreigaben","i-archive",[]],
      ["home-assistant","Home Assistant","Assist und freigegebene Geräte","i-settings"],
      ["n8n","n8n","Workflows und Automatisierung","i-panel"],
      ["nextcloud","Nextcloud","Dateien und Nextcloud Talk","i-file",["nextcloud","nextcloud-talk"]],
      ["briefing","Daily Briefing","Nachrichten lesen und freigegeben versenden","i-chat",["briefing-mail-read","briefing-mail"]],
      ["smtp","SMTP","Ausgehende E-Mail","i-send"],
    ]},
    {title:"Modelle und Wissen", entries:[
      ["ollama","Ollama","Lokale Sprachmodelle und Embeddings","i-spark"],
      ["llm","OpenAI-kompatible LLM-Fassade","Externe Modellverbindung","i-chat"],
      ["docling","Docling Serve","Dokumentanalyse","i-file"],
      ["reranker","Externer Reranker","Reihenfolge der Wissensquellen","i-archive"],
      ["providers","Externe Datenanbieter","Zusätzliche Datenquellen","i-panel"],
    ]},
    {title:"System", entries:[["trc","TRC-AI","App-Adresse, Ingress und Proxy","i-settings"]]},
  ].map(group => ({title:group.title, entries:group.entries.map(([id,title,description,icon,keys]) =>
    ({id,title,description,icon,keys:keys ?? [id]}))}));
  const known = groups.flatMap(group => group.entries);
  const legacyKeys = ["couchdb","obsidian"];
  const newKey = "__new__";
  const services = new Map();
  const form = byId("network-form");
  const editor = byId("integration-editor");
  const status = byId("network-result");
  const test = byId("network-test");
  const mobile = matchMedia("(max-width: 62rem)");
  const time = new Intl.DateTimeFormat("de-AT",{dateStyle:"medium",timeStyle:"short"});
  let selected, profile, vaultStatus, sequence = 0, busy = false;

  function el(tag, label = "", css = "") {
    const node = document.createElement(tag);
    node.textContent = label;
    if (css) node.className = css;
    return node;
  }

  function button(label, action, css) {
    const node = el("button",label,css);
    node.type = "button";
    node.addEventListener("click",action);
    return node;
  }

  function icon(id) {
    const svg = document.createElementNS("http://www.w3.org/2000/svg","svg");
    const use = document.createElementNS(svg.namespaceURI,"use");
    use.setAttribute("href","#"+id);
    svg.classList.add("icon");
    svg.setAttribute("aria-hidden","true");
    svg.append(use);
    return svg;
  }

  function definitions(list, pairs) {
    list.replaceChildren(...pairs.map(([label,value]) => {
      const row = el("div");
      row.append(el("dt",label),el("dd",value || "–"));
      return row;
    }));
  }

  function configured(row) {
    return Boolean(row?.enabled || row?.internal_url || row?.public_url || row?.has_credential ||
      row?.auth_mode !== undefined && row.auth_mode !== "none" || row?.credential_reference ||
      row?.timeout_seconds !== null && row?.timeout_seconds !== undefined || row?.tls_verification === "custom_ca");
  }

  function grouped() {
    const keys = new Set([...known.flatMap(entry=>entry.keys),...legacyKeys]);
    const extras = [...services.values()].filter(row=>!keys.has(row.key)).map(row=>({
      id:row.key,title:row.label,description:"Eigenes Dienstprofil",icon:"i-panel",keys:[row.key],
    }));
    return extras.length ? [...groups,{title:"Eigene Dienste",entries:extras}] : groups;
  }

  function state(entry) {
    if (entry.id === "obsidian") {
      const {vaults = [], worker = {}} = vaultStatus || {};
      if (!vaultStatus) return ["muted","Status offen","LiveSync"];
      if (!vaults.length) return ["muted","Nicht eingerichtet","0 Vaults"];
      const active = vaults.filter(vault => vault.enabled && !vault.sync?.paused);
      const detail = `${active.length} von ${vaults.length} aktiv`;
      if (worker.paused) return ["warn","Pausiert",detail];
      if (!active.length) return ["muted","Deaktiviert",detail];
      if (active.some(vault => vault.sync?.state === "error")) return ["bad","Sync-Fehler",detail];
      if (active.some(vault => vault.sync?.state === "running")) return ["warn","Synchronisiert gerade",detail];
      if (active.some(vault => vault.last_success)) return ["good","Synchronisiert",detail];
      return ["warn","Erster Abgleich offen",detail];
    }
    const rows = entry.keys.map(key=>services.get(key));
    const active = rows.filter(row=>row?.enabled);
    if (!active.length) {
      return ["muted",rows.some(configured) ? "Deaktiviert" : "Nicht eingerichtet","Inaktiv"];
    }
    const activeLabel = rows.length > 1 ? `${active.length} von ${rows.length} aktiv` : "Aktiv";
    if (active.some(row=>row.last_check && row.last_check.status !== "available")) return ["bad","Fehler",activeLabel];
    if (active.every(row=>row.last_check?.status === "available")) return ["good","Verbunden",activeLabel];
    return ["warn","Prüfung offen",activeLabel];
  }

  function badge(tone, label) {
    const node = el("span",label,"integration-badge");
    node.dataset.tone = tone;
    return node;
  }

  function catalog() {
    const entries = grouped();
    let healthy = 0, attention = 0, total = 0;
    byId("integration-list").replaceChildren(...entries.map(group => {
      const section = el("section","","integration-group");
      section.append(el("h2",group.title));
      for (const entry of group.entries) {
        const [tone,label,activity] = state(entry);
        total++;
        if (tone === "good") healthy++;
        if (tone === "bad") attention++;
        const choice = button("",()=>choose(entry.id),"integration-choice");
        choice.dataset.integration = entry.id;
        if (entry.id === selected) choice.setAttribute("aria-current","true");
        const symbol=el("span","","integration-symbol");
        symbol.append(icon(entry.icon));
        const text=el("span","","integration-choice-text");
        text.append(el("strong",entry.title),el("span",entry.description,"integration-summary"));
        const indicators=el("span","","integration-indicators");
        indicators.append(badge(tone,label),el("span",activity,"integration-activity"));
        choice.append(symbol,text,indicators);
        section.append(choice);
      }
      return section;
    }));
    definitions(byId("integration-metrics"),[
      ["Integrationen",String(total)],["Verbindung bestätigt",String(healthy)],["Mit Fehler",String(attention)],
    ]);
  }

  function entryFor(key) {
    return grouped().flatMap(group=>group.entries).find(entry=>entry.id===key);
  }

  function selectedEntry() {
    return selected === newKey
      ? {id:newKey,title:"Neuer Dienst",description:"Ein eigenes Verbindungsprofil einrichten.",icon:"i-panel",keys:[]}
      : entryFor(selected);
  }

  function headline() {
    const entry = selectedEntry();
    if (!entry) return;
    byId("integration-name").textContent=entry.title;
    byId("integration-description").textContent=entry.description;
    byId("integration-symbol").replaceChildren(icon(entry.icon));
    const [tone,label,activity] = state(entry);
    byId("integration-status").replaceChildren(badge(tone,label),el("span",activity,"integration-activity"));
  }

  function profileTabs(target, keys, label) {
    target.replaceChildren(...keys.map(key=>{
      const choice = button(label(key),()=>{
        if (busy) return;
        profile=key;
        draw();
      },"admin-button secondary");
      choice.setAttribute("aria-pressed",String(profile===key));
      return choice;
    }));
  }

  function choose(key) {
    if (busy) return;
    selected=key;
    const entry=selectedEntry();
    profile=selected === newKey ? newKey : entry?.keys.find(id=>configured(services.get(id))) || entry?.keys[0];
    draw();
    if (entry) {
      byId("integration-name").focus({preventScroll:true});
      if (mobile.matches) byId("workspace").scrollTop=0;
    } else {
      byId("integration-index").querySelector("button")?.focus({preventScroll:true});
    }
  }

  function draw() {
    catalog();
    const entry = selectedEntry();
    const obsidian = entry?.id === "obsidian";
    byId("integration-layout").dataset.view = entry ? "detail" : "list";
    byId("integration-overview").hidden = Boolean(entry);
    byId("integration-detail").hidden = !entry;
    byId("integration-obsidian").hidden = !obsidian;
    byId("integration-profile").hidden = !entry || obsidian;
    byId("integration-startup").hidden = entry?.id !== "trc";
    const tabs=byId("integration-profiles");
    tabs.hidden = !(entry?.keys.length > 1);
    headline();
    if (!entry) return;
    if (obsidian) {
      const keys = legacyKeys.filter(key=>configured(services.get(key)));
      byId("obsidian-legacy").hidden = !keys.length;
      profileTabs(byId("obsidian-legacy-profiles"),keys,key=>key==="couchdb"?"CouchDB-Serverprofil":"Allgemeines Serverprofil");
      if (keys.includes(profile)) {
        byId("obsidian-legacy-slot").append(editor);
        showProfile();
      } else {
        byId("integration-editor-slot").append(editor);
      }
      return;
    }
    byId("integration-editor-slot").append(editor);
    profileTabs(tabs,entry.keys,key=>services.get(key)?.label || key);
    showProfile();
  }

  function showCredentialFields() {
    const mode = byId("network-auth").value;
    byId("network-credentials").hidden = mode === "none";
    byId("network-name-label").hidden = mode !== "basic";
  }

  function showProfile() {
    const row=services.get(profile) || {};
    const trc=profile==="trc";
    form.reset();
    form.hidden=!trc;
    byId("network-inline").hidden=trc || profile===newKey;
    byId("network-inline").setAttribute("aria-expanded",String(!form.hidden));
    byId("network-custom").hidden=profile!==newKey;
    byId("network-key").required=profile===newKey;
    byId("network-enabled").checked=Boolean(row.enabled);
    byId("network-internal").value=row.internal_url ?? "";
    byId("network-public").value=row.public_url ?? "";
    byId("network-internal").disabled=byId("network-public").disabled=trc;
    byId("network-reference").value=row.credential_reference ?? "";
    byId("network-timeout").value=row.timeout_seconds ?? "";
    byId("network-auth").value=row.auth_mode ?? "none";
    byId("network-tls").value=row.tls_verification ?? "system";
    byId("network-credential").textContent=row.has_credential ? "Zugangsdaten sind gespeichert." : "";
    byId("network-profile-title").textContent=legacyKeys.includes(profile)
      ? (profile==="couchdb" ? "CouchDB-Serverprofil" : "Allgemeines Serverprofil") : "Verbindung";
    test.disabled=busy || !row.enabled;
    test.hidden=profile===newKey;
    byId("network-wizard").hidden=trc;
    byId("network-wizard").textContent=configured(row) ? "Geführt bearbeiten" : "Einrichtung starten";
    status.textContent="";
    const last=row.last_success_at ? time.format(new Date(row.last_success_at)) : "noch keine";
    byId("network-check").textContent=(row.last_check?.message ?? "Noch nicht geprüft.")+" Letzte erfolgreiche Prüfung · "+last;
    definitions(byId("network-facts"),[
      ["Interne Adresse",row.internal_url],["Öffentliche Adresse",row.public_url],
      ["Anmeldung",row.has_credential ? "Zugangsdaten gespeichert" : {basic:"Benutzername und Passwort",bearer:"Token erwartet"}[row.auth_mode] || "Keine"],
    ]);
    showCredentialFields();
  }

  async function load() {
    const signal=session.signal;
    const request=++sequence;
    const marker=byId("network-load");
    marker.textContent=services.size ? "" : "Integrationen werden geladen …";
    try {
      const {startup,connection,services:rows}=await api("admin/network");
      if (signal.aborted || request!==sequence) return;
      services.clear();
      for (const row of rows) services.set(row.key,row);
      definitions(byId("network-startup"),[
        ["Interne Adresse",startup.network_internal_url],["Öffentliche Adresse",startup.network_public_url],
        ["Proxy-Modus",startup.network_proxy_mode==="direct"?"Direkt":"Vertrauenswürdiger Proxy"],
        ["Proxy-Adressen",startup.network_trusted_proxies.join(", ")],
        ["TLS-Modus",startup.network_tls_mode==="proxy_https"?"HTTPS am Proxy":"HTTP im internen Netz"],
        ["Eigene CA",startup.network_ca_file],["Standard-Zeitlimit",`${startup.network_timeout_seconds} s`],
        ["Aktueller Zugriff",connection.trusted_proxy?"Vertrauenswürdiger Proxy":"Direkt oder HA Ingress"],
      ]);
      if (selected !== newKey && !entryFor(selected)) selected=profile=undefined;
      marker.textContent="";
      draw();
    } catch (error) {
      if (!signal.aborted && request===sequence) {
        marker.textContent=error.message;
        draw();
      }
    }
    if (!signal.aborted && request===sequence) void window.obsidian?.load();
  }

  function networkCommand(key, get = byId) {
    const auth = get("network-auth").value;
    const command = {
      enabled:get("network-enabled").checked,
      internal_url:key==="trc"?"":get("network-internal").value,
      public_url:key==="trc"?"":get("network-public").value,
      auth_mode:auth,credential_reference:get("network-reference").value,
      timeout_seconds:get("network-timeout").valueAsNumber || null,tls_verification:get("network-tls").value,
    };
    if (auth!=="none") {
      if (get("network-name").value && auth==="basic") command.username=get("network-name").value;
      if (get("network-secret").value) command.secret=get("network-secret").value;
      command.remove_secret=get("network-remove").checked;
    }
    return command;
  }

  async function save(key, command) {
    return api(`admin/network/services/${encodeURIComponent(key)}`,jsonBody("PUT",command));
  }

  async function operate(action, done) {
    if (busy) return;
    const signal=session.signal;
    busy=true;
    const triggeringProfile=profile;
    try {
      const result=await action();
      if (!signal.aborted && profile===triggeringProfile) done(result);
    } catch (error) {
      if (!signal.aborted && profile===triggeringProfile) status.textContent=error.message;
    } finally {
      if (!signal.aborted) busy=false;
    }
  }

  form.addEventListener("submit",event=>{
    event.preventDefault();
    const key=profile;
    void operate(()=>save(key,networkCommand(key)),result=>{
      services.set(key,result);
      draw();
      status.textContent="Gespeichert. Änderungen sind sofort aktiv.";
    });
  });
  form.addEventListener("input",()=>{status.textContent="Ungespeicherte Änderungen.";});
  byId("network-auth").addEventListener("change",showCredentialFields);
  byId("network-inline").addEventListener("click",event=>{
    form.hidden=!form.hidden;
    event.currentTarget.setAttribute("aria-expanded",String(!form.hidden));
  });
  test.addEventListener("click",()=>{
    if (busy || test.disabled) return;
    const key=profile;
    test.disabled=true;
    status.textContent="Gespeicherte Verbindung wird geprüft …";
    void operate(()=>api(`admin/network/services/${encodeURIComponent(key)}/test`,{method:"POST",timeout:40000}),row=>{
      services.set(key,row);
      draw();
      if (row.last_check) status.textContent=row.last_check.message;
    }).finally(()=>{if (profile===key) test.disabled=!services.get(key)?.enabled;});
  });

  function wizard() {
    if (busy || !profile) return;
    const editing=profile;
    const controls=new Map([...form.querySelectorAll("[id]")].map(node=>[node.id,node]));
    const get=id=>controls.get(id);
    const key=()=>editing===newKey ? get("network-key").value.trim() : editing;
    const slots=new Map();
    function lift(node) {
      if (!slots.has(node)) {
        const placeholder=document.createComment("setup wizard");
        node.before(placeholder);
        slots.set(node,placeholder);
      }
      return node;
    }
    const picked=(...ids)=>ids.map(id=>lift(get(id).closest("label")));
    const title=services.get(editing)?.label || "Neuer Dienst";
    const result=el("p");
    result.setAttribute("role","status");
    const check=setupWizard.button("Verbindung testen");
    const internal=get("network-internal");
    const signature=()=>JSON.stringify([key(),networkCommand(key(),get)]);
    let verified="", saved;
    form.hidden=true;
    internal.required=true;

    check.addEventListener("click",async()=>{
      check.disabled=true;
      const tested=signature();
      result.textContent="Die Verbindung wird geprüft …";
      try {
        const response=await api(`admin/network/services/${encodeURIComponent(key())}/preview`,{
          ...jsonBody("POST",networkCommand(key(),get)),timeout:40000,
        });
        verified=response.status==="available"?tested:"";
        result.textContent=response.message;
      } catch (error) {
        verified="";
        result.textContent=error.message;
      } finally {check.disabled=false;}
    });

    setupWizard.open({title,steps:[
      {title:"Dienstadresse",description:"Gib die interne Basisadresse ein. Öffentliche Adressen sind optional.",
       fields:()=>[...(editing===newKey?[lift(get("network-custom"))]:[]),...picked("network-internal","network-public")],
       validate:()=>{
         if (editing===newKey && (services.has(key()) || legacyKeys.includes(key()) || !/^[a-z][a-z0-9_-]{1,39}$/.test(key())))
           throw new Error("Wähle eine neue Dienstkennung. Bestehende Profile findest du in ihrer Integration.");
       }},
      {title:"Anmeldung",description:"Gespeicherte Zugangsdaten kannst du für dieselbe Adresse weiterverwenden.",
       fields:()=>[...picked("network-auth"),lift(get("network-credentials"))]},
      {title:"Verbindung prüfen",description:"Der Test prüft die Eingaben, bevor du das Dienstprofil speicherst.",
       fields:()=>[...picked("network-tls","network-timeout"),check,result],
       validate:()=>{if (verified!==signature()) throw new Error("Prüfe zuerst die aktuelle Verbindung.");}},
      {title:"Zusammenfassung",description:"Prüfe die Adresse und entscheide, ob die Verbindung aktiv sein soll.",
       fields:()=>[el("p",title+" · "+internal.value),...picked("network-reference","network-enabled")]},
    ],onClose:()=>{
      internal.required=false;
      for (const [node,placeholder] of slots) placeholder.replaceWith(node);
      if (accessRole!=="admin") return;
      if (saved) {
        services.set(saved.key,saved);
        if (editing===newKey) selected=profile=saved.key;
        draw();
        status.textContent="Dienstprofil gespeichert.";
      } else draw();
    },finish:async()=>{saved=await save(key(),networkCommand(key(),get));}});
  }

  byId("network-wizard").addEventListener("click",wizard);
  byId("integration-back").addEventListener("click",()=>choose());
  byId("integration-new").addEventListener("click",()=>{if (!busy) {choose(newKey); wizard();}});

  window.integrations={load,obsidian(data){
    vaultStatus=data;
    catalog();
    if (selected==="obsidian") headline();
  },reset(){
    sequence++;
    selected=profile=vaultStatus=undefined;
    services.clear();
    busy=false;
    form.reset();
    byId("network-load").textContent="";
    byId("network-result").textContent="";
    byId("network-startup").replaceChildren();
    byId("network-facts").replaceChildren();
    draw();
  }};
})();
