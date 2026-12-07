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
    ready:"Geprüft",running:"Synchronisiert",idle:"Bereit",error:"Fehler",paused:"Pausiert",stopped:"Gestoppt",
    authentication:"Zugang abgelehnt",couchdb_response:"Datenbankantwort prüfen",
    couchdb_unavailable:"CouchDB nicht erreichbar",cli_fetch_failed:"LiveSync-Export fehlgeschlagen",
    proxy_rejected_request:"Unzulässige CouchDB-Anfrage blockiert",remote_changed_during_export:"Vault änderte sich während des Exports",
    mass_deletion_protected:"Massenlöschschutz aktiv",verified:"Abgleich bestätigt",
    livesync_settings_mismatch:"LiveSync-Parameter passen nicht zum Vault",
    livesync_decryption:"Verschlüsselungsprofil oder Passphrase prüfen",
  };
  const route = "admin/obsidian";
  const values = {};
  let vaults = [], editing = "";
  const form = byId("obsidian-manual");
  const setup = byId("obsidian-setup");
  const message = (value) => { byId("obsidian-message").textContent=value; };
  const post = (body) => ({method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
  const stamp = (value) => value ? new Date(value).toLocaleString("de-AT") : "–";

  function button(label, call) {
    const element = document.createElement("button");
    element.type = "button";
    element.textContent = label;
    element.addEventListener("click", async () => {
      element.disabled = true;
      try { await call(); } catch (error) { message(error.message); }
      finally { element.disabled = false; }
    });
    return element;
  }

  for (const [key,label,type,example,min,max] of fields) {
    const wrapper = document.createElement("label");
    const control = document.createElement(type==="textarea" ? "textarea" : "input");
    if (type!=="textarea") control.type=type;
    if (type==="checkbox") {
      wrapper.className="check";
      wrapper.append(control,document.createTextNode(label));
    } else {
      wrapper.append(document.createTextNode(label),control);
      if (type==="password") control.autocomplete="new-password";
      if (type==="number") {
        control.min=min; control.max=max; control.required=true;
      }
      if (typeof example === "string") control.placeholder=example;
    }
    if (["label","url","database"].includes(key)) control.required=true;
    values[key]=control;
    byId("obsidian-fields").append(wrapper);
  }

  function edit(row) {
    editing = row?.id || "";
    byId("obsidian-form-title").textContent = row ? "Vault bearbeiten · "+row.label : "Vault manuell hinzufügen";
    for (const [key,,type,example] of fields) {
      const field=values[key], value=row?.[key];
      if (type==="checkbox") field.checked=value ?? example;
      else if (type==="password") field.value="";
      else if (type==="number") field.value=value ?? example;
      else field.value=Array.isArray(value) ? value.join("\n") : value ?? "";
    }
    form.open=true;
  }
  edit(null);
  form.open=false;
  byId("obsidian-new").addEventListener("click",() => edit(null));

  function projection() {
    return Object.fromEntries(fields.flatMap(([key,,type]) => {
      const control=values[key];
      if (type==="password" && !control.value && editing) return [];
      const value=type==="checkbox" ? control.checked : type==="number" ? control.valueAsNumber :
        type==="textarea" ? control.value.split("\n").map(v=>v.trim()).filter(Boolean) : control.value;
      return [[key,value]];
    }));
  }
  byId("obsidian-config").addEventListener("submit",async event=>{
    event.preventDefault();
    try {
      const payload=projection();
      const saved=editing ? await api(route+"/"+editing,{...post({profile:payload}),method:"PUT"})
                           : await api(route,post(payload));
      message("Vault gespeichert. Der Sync-Dienst übernimmt die Konfiguration.");
      edit(saved);
      await load();
    } catch (error) { message(error.message); }
  });
  byId("obsidian-draft-check").append(button("Verbindung testen",async()=>{
    if (!byId("obsidian-config").reportValidity()) return;
    await api(route+"/test",post({profile:projection(),vault:editing||null}));
    message("CouchDB-Datenbank erreichbar. Die Entschlüsselung wird beim Export geprüft.");
  }));

  async function importProfile(preview) {
    const body=Object.fromEntries(new FormData(setup));
    const data=await api(route+"/setup?preview="+preview,{...post(body),timeout:40000});
    message("LiveSync-Profil "+(preview?"erkannt":"gespeichert")+" · "+data.database+" · "+(data.encrypt?"verschlüsselt":"unverschlüsselt"));
    if (!preview) { setup.reset(); await load(); }
  }
  setup.addEventListener("submit",async event=>{
    event.preventDefault();
    try { await importProfile(false); } catch (error) { message(error.message); }
  });
  byId("obsidian-setup-check").append(button("Verbindung testen und Vorschau",async()=>{
    if (setup.reportValidity()) await importProfile(true);
  }));
  function detail(row) {
    const li=document.createElement("li"), heading=document.createElement("strong"), info=document.createElement("p");
    heading.textContent=row.label;
    info.textContent=[errorLabels[row.sync.state]||row.sync.state||"Bereit",row.files+" Dateien",
      (row.indexed??"–")+" indexiert",(row.pending??"–")+" ausstehend",(row.index_errors??"–")+" Indexfehler",
      (row.bytes/1048576).toLocaleString("de-AT",{maximumFractionDigits:2})+" MiB",
      row.last_seconds==null?null:row.last_seconds.toLocaleString("de-AT")+" s",
      row.export_peak_kib==null?null:Math.round(row.export_peak_kib/1024)+" MiB Export-Spitzenwert",
      stamp(row.last_success)].filter(value=>value!==null).join(" · ");
    const actions=document.createElement("div");
    actions.className="document-actions";
    actions.append(button("Bearbeiten",()=>edit(row)),button("Verbindung testen",async()=>{
      await api(route+"/"+row.id+"/test",post({}));
      message("CouchDB-Datenbank erreichbar.");
    }));
    for (const action of ["sync",row.sync.paused?"resume":"pause","reindex","rebuild","remove"]) {
      actions.append(button(labels[action],async()=>{
        const confirmed=["rebuild","remove"].includes(action);
        if (confirmed && !confirm(action==="remove" ?
            "Vault-Profil, Spiegel und Suchindex lokal aus TRC entfernen? CouchDB bleibt unverändert." :
            "Einen neuen lokalen Spiegel aus CouchDB erstellen? Der bisherige Spiegel bleibt bis zum Erfolg verfügbar.")) return;
        await api(route+"/"+row.id+"/action",post({action,confirmed}));
        if (action==="remove" && editing===row.id) edit(null);
        message("Auftrag übernommen."); await load();
      }));
    }
    const logs=document.createElement("details"), summary=document.createElement("summary"), entries=document.createElement("ul");
    summary.textContent="Protokoll";
    for (const event of row.sync.events||[]) {
      const item=document.createElement("li");
      item.textContent=stamp(event.at)+" · "+(errorLabels[event.event]||event.event);
      entries.append(item);
    }
    logs.append(summary,entries);
    li.append(heading,info,actions,logs);
    return li;
  }

  async function load() {
    try {
      const data=await api(route);
      vaults=data.vaults;
      byId("obsidian-count").textContent=vaults.length+" eingerichtet · "+vaults.filter(v=>v.enabled&&!v.sync.paused).length+" aktiv";
      byId("obsidian-vaults").replaceChildren(...vaults.map(detail));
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
    } catch (error) { message(error.message); }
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
    setup.reset();
    edit(null);
    form.open=false;
    vaults=[];
    byId("obsidian-vaults").replaceChildren();
    byId("obsidian-note-text").textContent="";
    if (byId("obsidian-note").open) byId("obsidian-note").close();
    message("");
  }
  window.obsidian={load,preview,reset};
})();
