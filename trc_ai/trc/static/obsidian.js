/* Obsidian configuration in the existing Control Center. */
(() => {
  const fields = [
    ["label","Vault-Name","text","IT-Wissen"],
    ["url","CouchDB-Basisadresse","url","https://couchdb.example:6984"],
    ["database","CouchDB-Datenbank","text","it-wissen"],
    ["username","CouchDB-Benutzer","text","obsidian-reader"],
    ["password","CouchDB-Passwort","password",""],
    ["encrypt","Ende-zu-Ende-Verschlüsselung","checkbox",false],
    ["passphrase","Vault-Passphrase","password",""],
    ["usePathObfuscation","Verschlüsselte Dateipfade wie im LiveSync-Profil","checkbox",false],
    ["encryptInternalMetadata","LiveSync-Einstellung «Encrypt internal metadata»","checkbox",true],
    ["useDynamicIterationCount","Dynamische Iterationszahl älterer LiveSync-E2EE-Profile","checkbox",false],
    ["handleFilenameCaseSensitive","Groß- und Kleinschreibung wie im LiveSync-Profil beachten","checkbox",false],
    ["ca","Zusätzlich vertrauenswürdige CA aus /ssl, optional","text","couchdb.pem"],
    ["timeout","Verbindungszeitlimit je HTTP-Anfrage in Sekunden (3–60)","number",15,3,60],
    ["enabled","Vault aktivieren und für lokale Aufträge freigeben","checkbox",true],
    ["automatic","Änderungsstand automatisch prüfen","checkbox",true],
    ["on_start","Beim Start des Sync-Dienstes prüfen","checkbox",true],
    ["interval","Prüfintervall in Sekunden (30–86400)","number",60,30,86400],
    ["markdown","Markdown-Notizen aufnehmen","checkbox",true],
    ["attachments","Unterstützte Anhänge ebenfalls aufnehmen","checkbox",false],
    ["deletions","Nach vollständigem Bestandsabgleich entfernte Dateien aus dem lokalen Index entfernen","checkbox",true],
    ["retry","Fehler nach ansteigender Wartezeit erneut prüfen","checkbox",true],
    ["include","Optional nur diese relativen Muster, je Zeile eines","textarea","Projekte/**"],
    ["exclude","Diese relativen Muster ausschließen, je Zeile eines","textarea","Privat/**"],
  ];
  const labels = {
    sync:"Synchronisieren",pause:"Pausieren",resume:"Fortsetzen",reindex:"Lokal neu indexieren",
    rebuild:"Lokalen Spiegel neu erstellen",remove:"Aus TRC entfernen",
  };
  const errorLabels = {
    ready:"Synchronisiert",running:"Synchronisiert gerade",idle:"Bereit",error:"Fehler",paused:"Pausiert",stopped:"Gestoppt",
    authentication:"Zugang abgelehnt",couchdb_response:"Datenbankantwort prüfen",
    couchdb_unavailable:"CouchDB nicht erreichbar",cli_fetch_failed:"LiveSync-Export fehlgeschlagen",
    cli_connection:"Die Verbindung wurde während des LiveSync-Exports unterbrochen",
    cli_resource_limit:"Der LiveSync-Export wurde wegen eines Ressourcenfehlers beendet",
    cli_local_storage:"Der LiveSync-Export konnte nicht in den lokalen Speicher schreiben",
    proxy_rejected_request:"Unzulässige CouchDB-Anfrage blockiert",remote_changed_during_export:"Vault änderte sich während des Exports",
    mass_deletion_protected:"Massenlöschschutz aktiv",verified:"Abgleich bestätigt",
    livesync_settings_mismatch:"LiveSync-Parameter passen nicht zum Vault",
    livesync_decryption:"Verschlüsselungsprofil oder Passphrase prüfen",
  };
  const route = "admin/obsidian";
  let vaults = [], loadId = 0;
  const message = (value) => { byId("obsidian-message").textContent=value; };
  const post = (body) => ({method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
  const stamp = (value) => value ? new Date(value).toLocaleString("de-AT") : "–";
  const make = (tag, text) => { const node = document.createElement(tag); node.textContent = text; return node; };
  const button = (label, action, variant) => {
    const node = setupWizard.button(label, variant);
    node.addEventListener("click", async () => {
      node.disabled = true;
      try { await action(); } catch (error) { message(error.message); }
      finally { node.disabled = false; }
    });
    return node;
  };

  function setupVault(row) {
    const v = {};
    function add(key, label, type, value, options = {}) {
      const field = make("label", "");
      const input = document.createElement(type === "textarea" ? "textarea" : "input");
      if (type !== "textarea") input.type = type;
      if (type === "checkbox") {
        input.checked = !!value;
        field.className = "check";
        field.append(input, document.createTextNode(label));
      } else {
        input.value = Array.isArray(value) ? value.join("\n") : value ?? "";
        field.append(document.createTextNode(label), input);
      }
      Object.assign(input, options);
      input.addEventListener("input", () => { input.setCustomValidity(""); check.disabled = false; });
      v[key] = {field, input};
      return field;
    }
    const check = setupWizard.button("Verbindung testen");
    const result = make("p", "");
    result.setAttribute("role", "status");
    const method = document.createElement("select");
    method.append(new Option("LiveSync-Setup-URI importieren", "uri"), new Option("Manuelle Einrichtung", "manual"));
    const methodField = make("label", "Einrichtungsmethode");
    methodField.append(method);
    const imported = () => !row && method.value === "uri";
    for (const [key,label,type,fallback,min,max] of fields) {
      const options = {};
      if (type === "password") options.autocomplete = "new-password";
      if (min !== undefined) Object.assign(options, {min,max,required:true});
      if (["label","url","database"].includes(key)) options.required = true;
      if (key === "label") options.maxLength = 100;
      if (key === "database") options.maxLength = 120;
      if (key === "url") options.maxLength = 512;
      if (type === "url") options.pattern = "https?://.+";
      const initial = type === "password" || type === "text" || type === "url" || type === "textarea" ? "" : fallback;
      add(key, label, type, (type === "password" ? "" : row?.[key]) ?? initial, options);
    }
    if (!row) {
      for (const key of ["automatic","on_start","deletions"]) v[key].input.checked = false;
    }
    add("indexing","Für die TRC-Wissenssuche indexieren","checkbox",row?.indexing ?? true);
    add("allow_private","Ordner namens „Privat“ ausdrücklich freigeben","checkbox",row?.allow_private ?? false);
    add("setup_uri","LiveSync-Setup-URI","password","",{autocomplete:"off",required:true,maxLength:32000});
    add("setup_passphrase","Setup-URI-Passphrase","password","",{autocomplete:"new-password",required:true,maxLength:2048});
    const names = (...keys) => keys.map(key => v[key].field);
    const options = ["ca","timeout","enabled","automatic","on_start","interval","markdown","attachments","deletions","retry","include","exclude","indexing","allow_private"];
    const encryption = ["encrypt","passphrase","usePathObfuscation","encryptInternalMetadata","useDynamicIterationCount","handleFilenameCaseSensitive"];
    const read = key => {
      const {input} = v[key];
      if (input.type === "checkbox") return input.checked;
      if (input.type === "number") return input.valueAsNumber;
      if (input.tagName === "TEXTAREA") return input.value.split("\n").map(line => line.trim()).filter(Boolean);
      return input.value.trim();
    };
    const payload = (keys, keepStored = false) => Object.fromEntries(keys
      .filter(key => !(keepStored && row && v[key].input.type === "password" && !v[key].input.value))
      .map(key => [key, read(key)]));
    function setupBody(synchronize = false) {
      return {...payload(["label","setup_uri","setup_passphrase","url"]), options:payload(options), synchronize};
    }
    const manualBody = () => payload(["label","url","database","username","password",...options,...encryption], true);
    const callSetup = (query, synchronize) => api(route + "/setup?" + query, {...post(setupBody(synchronize)),timeout:40000});
    const identity = make("p", "");
    let decoded, decodedInput, tested;
    const signature = () => JSON.stringify(imported() ? setupBody() : manualBody());
    async function decode() {
      const signature = JSON.stringify(payload(["setup_uri","setup_passphrase"]));
      if (signature === decodedInput && decoded) return;
      const body = setupBody();
      body.url = "";
      const data = await api(route + "/setup?preview=true&decode_only=true", {...post(body),timeout:40000});
      decoded = data;
      decodedInput = signature;
      v.url.input.value = decoded.url;
    }
    function connectionSummary() {
      const data = imported() ? decoded : manualBody();
      identity.textContent = (data ? data.database + " · " + (data.encrypt ? "LiveSync-Verschlüsselung erkannt" : "Unverschlüsselt") : "");
      return identity;
    }
    async function compare() {
      if (!v.url.input.reportValidity()) return false;
      const pending = signature();
      if (imported()) await callSetup("preview=true");
      else await api(route+"/test", {...post({profile:manualBody(),vault:row?.id || null}),timeout:40000});
      tested = pending;
      result.textContent = "CouchDB erreichbar. Anmeldung und Datenbank geprüft. Entschlüsselung, Synchronisation und Indexierung werden erst beim jeweiligen Vorgang geprüft.";
      return true;
    }
    check.addEventListener("click", async () => {
      check.disabled = true;
      result.textContent = "Verbindung wird geprüft …";
      try { await compare(); } catch (error) { result.textContent = error.message; }
      finally { check.disabled = false; }
    });
    function advanced(title, keys) {
      const detail = make("details", "");
      detail.append(make("summary", title), ...names(...keys));
      return detail;
    }
    const steps = [
      {title:"Methode und Vault-Name",description:"Wähle die Herkunft der CouchDB-Daten für diesen Vault.",
       when:()=>!row, fields:()=>[methodField,...names("label")]},
      {title:"Setup-URI",description:"In Obsidian unter Self-hosted LiveSync eine Setup-URI kopieren.",
       when:imported, fields:()=>names("setup_uri")},
      {title:"Setup-URI-Passphrase",description:"Dieses Passwort öffnet die Setup-URI. Die Vault-Passphrase entschlüsselt später die Notizen.",
       when:imported, fields:()=>names("setup_passphrase"), validate:decode},
      {title:"CouchDB-Zugang",description:"Gib die Basisadresse und die Datenbank ein. Leere Passwortfelder behalten beim Bearbeiten das gespeicherte Passwort.",
       when:()=>!imported(),fields:()=>[...(row ? names("label") : []),...names("url","database","username","password")],
       validate:()=>{if (!/^[a-z][a-z0-9_$()+-]{0,119}$/.test(read("database")))
         throw new Error("Gib den CouchDB-Datenbanknamen in Kleinbuchstaben an.");}},
      {title:"Verschlüsselung",description:"Übernimm die Vault-Einstellungen aus LiveSync.",
       when:()=>!imported(),fields:()=>[...names("encrypt","passphrase"),advanced("Erweiterte Verschlüsselung", encryption.slice(2))]},
      {title:"Verbindung prüfen",description:"Bei Bedarf kannst du für TRC eine intern erreichbare Adresse verwenden.",
       fields:()=>{if (tested !== signature()) result.textContent="";return [connectionSummary(), ...(imported() ? names("url") : []), advanced("TLS und Zeitlimit", ["ca","timeout"]),check,result];},
       validate:()=>{if (tested !== signature()) throw new Error("Prüfe zuerst die aktuelle Verbindung.");}},
      {title:"Inhalte und Berechtigungen",description:"Ein Pfadmuster pro Zeile, zum Beispiel Gemeinsam/** oder KI/**. Ausschlüsse haben Vorrang. Ordner namens Privat bleiben standardmäßig gesperrt.",
       fields:()=>names("markdown","attachments","include","exclude","indexing","allow_private"),
       validate:()=>{
         if (!read("markdown") && !read("attachments")) throw new Error("Wähle mindestens eine Dokumentart.");
         for (const key of ["include","exclude"]) {
           const list = read(key);
           if (list.length > 32 || list.some(x=>x.startsWith("/") || x.includes("\\") || x.split("/").includes("..") || x.length > 200))
             throw new Error("Gib bis zu 32 relative Pfadmuster pro Feld an.");
         }
       }},
      {title:"Synchronisationsverhalten",description:"Automatische Läufe und Startabgleich lassen sich getrennt einschalten.",
       fields:()=>names("enabled","automatic","on_start","interval","deletions","retry")},
      {title:"Zusammenfassung",description:"Prüfe Verbindung, Freigaben und den ersten Lauf.",
       fields:()=>[make("p",read("label") + " · " + (imported()?decoded.database:read("database")) + " · " + read("url")),
         make("p","Aufnehmen · " + (read("include").join(", ") || "Alle freigegebenen Ordner")),
         make("p","Ausschließen · " + ([...new Set([...read("exclude"),...(read("allow_private")?[]:["Privat/**"])])].join(", ") || "Keine zusätzlichen Ausschlüsse")),
         make("p",(read("indexing")?"Indexierung freigegeben":"Indexierung deaktiviert") + " · " +
           (read("enabled")?"Vault aktiv":"Vault deaktiviert") + " · " + (read("automatic")?"Automatik aktiv":"Automatik aus") +
           " · " + (read("on_start")?"Beim Start prüfen":"Beim Start aus"))]},
    ];
    async function save(synchronize) {
      if (imported()) await callSetup("preview=false", synchronize);
      else {
        const path = row ? route+"/"+row.id : route+"/configure";
        await api(path,{...post({profile:manualBody(),synchronize}),method:row?"PUT":"POST",timeout:40000});
      }
      message(synchronize ? "Gespeichert. Synchronisation angefordert." : "Vault gespeichert.");
      await load();
    }
    setupWizard.open({title:row ? "Vault-Einstellungen" : "Obsidian einrichten",steps,
      finish:()=>save(false),alternate:{label:"Speichern und synchronisieren",run:()=>save(true),when:()=>read("enabled")}});
  }
  byId("obsidian-new").addEventListener("click",()=>setupVault());
  function detail(row) {
    const li=document.createElement("li"), heading=document.createElement("strong"), info=document.createElement("p");
    heading.textContent=row.label;
    const header = make("div","");
    header.className = "vault-heading";
    heading.className = "vault-name";
    const flags = make("div","");
    flags.className = "vault-tags";
    const syncStatus=make("span",errorLabels[row.sync.state]||row.sync.state||"Bereit");
    syncStatus.className="integration-badge";
    syncStatus.dataset.tone = row.sync.state==="error" ? "bad" : row.sync.state==="ready" ? "good" :
      row.sync.state==="running" ? "warn" : "muted";
    flags.append(syncStatus,make("span",row.enabled&&!row.sync.paused?"Aktiv":"Inaktiv"));
    header.append(heading,flags);
    info.className="admin-status";
    info.textContent="Letzter erfolgreicher Abgleich · "+stamp(row.last_success);
    const metrics=make("dl","");
    metrics.className="vault-metrics";
    for (const [label,value] of [
      ["Dateien",row.files],["Indexiert",row.indexed],["Wartend",row.pending],
      ["Spiegel",(row.bytes/1048576).toLocaleString("de-AT",{maximumFractionDigits:2})+" MiB"],
    ]) {
      const item=make("div","");
      item.append(make("dt",label),make("dd",String(value??"–")));
      metrics.append(item);
    }
    const error=make("p",[
      row.sync.error ? errorLabels[row.sync.error] || row.sync.error : "",
      Number.isInteger(row.sync.diagnostic?.exit_code) ? "Export · Exit "+row.sync.diagnostic.exit_code : "",
      row.index_errors ? row.index_errors+" Indexfehler" : "",
    ].filter(Boolean).join(" · "));
    error.className="vault-error";
    error.hidden=!error.textContent;
    li.className = "admin-vault-row";
    const actions = document.createElement("div");
    actions.className = "document-actions";
    const menu = document.createElement("details");
    menu.className = "admin-vault-menu";
    const summary = make("summary","⋯");
    summary.setAttribute("aria-label","Weitere Vault-Aktionen");
    const secondary = document.createElement("div");
    secondary.className="document-actions";
    const state = make("p", row.last_success ? "Verbindung beim letzten erfolgreichen Abgleich bestätigt" : "Verbindung noch nicht bestätigt");
    state.className = "admin-status";
    state.setAttribute("role","status");
    const syncButton = button(labels.sync, () => dispatch("sync"), "primary");
    syncButton.disabled = !row.enabled || row.sync.paused;
    actions.append(syncButton,button("Einstellungen",()=>setupVault(row)),menu);
    secondary.append(button("Verbindung testen",async()=>{
      state.textContent="Verbindung wird geprüft …";
      try {
        await api(route+"/"+row.id+"/test",{...post({}),timeout:40000});
        state.textContent="CouchDB erreichbar, Anmeldung und Datenbank bestätigt.";
      } catch (error) {
        state.textContent=error.message;
      }
    }));
    async function dispatch(action) {
      const confirmed=["rebuild","remove"].includes(action);
      if (confirmed && !confirm(action==="remove" ?
          "Vault-Profil, Spiegel und Suchindex lokal aus TRC entfernen?" :
          "Lokalen Spiegel aus CouchDB neu aufbauen?")) return;
      await api(route+"/"+row.id+"/action",post({action,confirmed}));
      message("Auftrag übernommen."); await load();
    }
    for (const action of [row.sync.paused?"resume":"pause","reindex","rebuild"]) {
      secondary.append(button(labels[action],()=>dispatch(action)));
    }
    const logs=document.createElement("details"), logTitle=make("summary","Protokoll"), entries=document.createElement("ul");
    for (const event of row.sync.events||[]) entries.append(make("li",stamp(event.at)+" · "+(errorLabels[event.event]||event.event)));
    logs.append(logTitle,entries);
    menu.append(summary,secondary,logs,button(labels.remove,()=>dispatch("remove"), "danger"));
    li.append(header,state,info,metrics,error,actions);
    return li;
  }

  async function load() {
    const request = ++loadId;
    try {
      const data=await api(route);
      if (request !== loadId) return;
      vaults=data.vaults;
      byId("obsidian-count").textContent=vaults.length+" eingerichtet · "+vaults.filter(v=>v.enabled&&!v.sync.paused).length+" aktiv";
      byId("obsidian-vaults").replaceChildren(...(vaults.length ? vaults.map(detail) : [
        make("li","Noch kein Vault eingerichtet."),
      ]));
      window.integrations?.obsidian(data);
      const worker=data.worker;
      byId("obsidian-worker").textContent=[
        errorLabels[worker.state]||"Startet",worker.queued+" wartend",
        vaults.find(v=>v.id===worker.vault)?.label,stamp(worker.last_success),
        worker.cpu_seconds==null?null:worker.cpu_seconds+" CPU-s",
        worker.worker_peak_kib==null?null:Math.round(worker.worker_peak_kib/1024)+" MiB Spitzen-RAM"
      ].filter(Boolean).join(" · ");
      const selector=byId("document-source"), previous=selector.value;
      selector.replaceChildren(new Option("Alle Dokumente",""),new Option("Manuelle Uploads","upload"),
        new Option("SMB-Dokumente","local"),new Option("Obsidian","obsidian"),
        ...vaults.map(v=>new Option(v.label,"obsidian-"+v.id)));
      selector.value=[...selector.options].some(option=>option.value===previous)?previous:"";
    } catch (error) { if (request === loadId) message(error.message); }
  }
  byId("obsidian-refresh").addEventListener("click",()=>void load());
  for (const [action,label] of [["start","Starten"],["stop","Stoppen"],["restart","Neu starten"]]) {
    byId("obsidian-service-actions").append(button(label,async()=>{
      await api("admin/obsidian-service",post({action})); await load();
    }));
  }
  async function preview(path) {
    const viewer=byId("obsidian-note"), content=byId("obsidian-note-text");
    byId("obsidian-note-title").textContent="Obsidian-Notiz";
    content.textContent="Lädt …";
    if (!viewer.open) viewer.showModal();
    try {
      const data=await api("intelligence/obsidian-note?"+new URLSearchParams({path}));
      byId("obsidian-note-title").textContent=data.path;
      content.textContent=data.text+(data.truncated?"\n\n[Vorschau gekürzt]":"");
    } catch (error) { content.textContent=error.message; }
  }
  function reset() {
    loadId++;
    vaults=[];
    byId("obsidian-vaults").replaceChildren();
    byId("obsidian-note-text").textContent="";
    if (byId("obsidian-note").open) byId("obsidian-note").close();
    message("");
  }
  window.obsidian={load,preview,reset};
})();
