(() => {
  const view = byId("backup-view");
  const notice = byId("backup-notice");
  const base = "admin/backup";
  const request = (route, method, value) => api(base + route, {
    method, headers:{"Content-Type":"application/json"}, body:JSON.stringify(value),
  });
  const stamp = new Intl.DateTimeFormat("de-DE", {dateStyle:"short", timeStyle:"short"});
  let catalog;
  let generation = 0;
  let active;


  function element(tag, value = "", style = "") {
    const node = document.createElement(tag);
    node.textContent = value;
    if (style) node.className = style;
    return node;
  }

  function button(label, action) {
    const node = element("button", label);
    node.type = "button";
    node.addEventListener("click", () => void run(node, action));
    return node;
  }

  async function run(node, action) {
    node.disabled = true;
    notice.textContent = "";
    try {
      await action();
    } catch (error) {
      notice.textContent = error.message;
    } finally {
      node.disabled = false;
    }
  }

  function card(title, ...nodes) {
    const node = element("section", "", "backup-card");
    node.append(element("h2", title), ...nodes);
    return node;
  }

  function actions(...nodes) {
    const node = element("div", "", "backup-actions");
    node.append(...nodes);
    return node;
  }

  function field(title, control) {
    const label = element("label", title);
    label.append(control);
    return label;
  }

  function input(type, value = "") {
    const node = element("input");
    node.type = type;
    if (value) node.value = value;
    if (type === "password") {
      node.autocomplete = "new-password";
      node.minLength = 12;
      node.maxLength = 256;
    }
    return node;
  }

  function select(options, initial) {
    const node = element("select");
    for (const [value, label] of Object.entries(options)) {
      const option = element("option", label);
      option.value = value;
      node.append(option);
    }
    node.value = initial;
    return node;
  }

  function setter(keys, initial, incompatible = {}) {
    const fields = element("fieldset");
    fields.append(element("legend", "Datenbereiche"));
    const rows = new Map();
    for (const key of keys) {
      const check = input("checkbox");
      check.checked = initial.includes(key) && !incompatible[key];
      check.disabled = Boolean(incompatible[key]);
      check.addEventListener("change", () => updateDependency());
      const label = element("label", "", "backup-area");
      label.append(check, element("span", (catalog.areas[key] || key) +
        (incompatible[key] ? ` · ${incompatible[key]}` : "")));
      fields.append(label);
      rows.set(key, check);
    }
    const explanation = element("p", "Wissensdaten benötigen die Obsidian-Konfiguration.", "backup-meta");
    fields.append(explanation);
    function updateDependency() {
      const mirror = rows.get("obsidian");
      const knowledge = rows.get("knowledge");
      explanation.hidden = !knowledge?.checked;
      if (mirror && knowledge?.checked) mirror.checked = true;
      if (mirror && !incompatible.obsidian) mirror.disabled = Boolean(knowledge?.checked);
    }
    updateDependency();
    return {fields, values() {return [...rows].filter(([, node]) => node.checked).map(([key]) => key);},
      apply(values) {
        for (const [key, node] of rows) node.checked = values.includes(key) && !incompatible[key];
        updateDependency();
      }};
  }

  async function task(route, command, report = () => {}) {
    if (active) throw new Error("Ein Backup-Vorgang läuft bereits.");
    active = true;
    const run = generation;
    try {
      const start = await request(route, "POST", command);
      while (run === generation) {
        const job = await api(`${base}/jobs/${start.job}`);
        if (run !== generation) break;
        report(job.message);
        if (job.state === "done") return job.result;
        if (!["queued","running"].includes(job.state)) throw new Error(job.message);
        await new Promise(resolve => setTimeout(resolve, 750));
      }
      throw new Error("Die Sitzung wurde beendet.");
    } finally {
      if (run === generation) active = undefined;
    }
  }

  function download(name, url) {
    const link = element("a");
    link.href = url;
    link.download = name;
    document.body.append(link);
    link.click();
    link.remove();
  }

  function createCard() {
    const template = select({settings:"Einstellungen", users:"Benutzerdaten", full:"Vollständig"}, "settings");
    const selection = setter(Object.keys(catalog.areas), catalog.presets.settings);
    template.addEventListener("change", () => selection.apply(catalog.presets[template.value]));
    const password = input("password");
    const secrets = input("checkbox");
    function create() {
      const templateField = field("Sicherungsvorlage", template);
      const extras = [field("Zugangsdaten ausdrücklich einschließen", secrets),field("Backup-Passwort", password)];
      let report;
      setupWizard.open({title:"Backup erstellen",finishLabel:"Backup erstellen",steps:[
        {title:"Umfang",description:"Wähle die Vorlage oder passe die Datenbereiche einzeln an.",
         fields:()=>[templateField,selection.fields],validate:()=>{
           if (!selection.values().length) throw new Error("Wähle mindestens einen Bereich.");
         }},
        {title:"Schutz",description:"Für vertrauliche Datenbereiche und Zugangsdaten ist ein Passwort erforderlich.",
         fields:()=>extras,validate:()=>{
           if ((secrets.checked || selection.values().some(key=>catalog.private.includes(key))) && password.value.length < 12)
             throw new Error("Ein Backup-Passwort mit mindestens 12 Zeichen ist erforderlich.");
         }},
        {title:"Zusammenfassung",description:"Prüfe die ausgewählten Bereiche vor dem Export.",
         fields:({announce})=>{report=announce;return [element("p",selection.values().map(key=>catalog.areas[key]).join(" · ")),
           element("p",password.value ? "Passwortverschlüsselt" : "Ohne Passwort")];}},
      ],onClose:()=>{ password.value=""; },finish:async()=>{
        const browser = Object.fromEntries([["theme","trc-theme"],["sidebar","trc-sidebar"]]
          .map(([key,name])=>[key,localStorage.getItem(name)]).filter(([,value])=>value));
        await task("/create",{areas:selection.values(),secrets:secrets.checked,password:password.value,browser},report);
        await load();
        notice.textContent = "Backup erstellt.";
      }});
    }
    return card("Backup erstellen", actions(button("Backup erstellen",create)));
  }

  function archivesCard() {
    const picker = input("file");
    picker.accept = ".trcb,.zip";
    const upload = button("Backup hochladen", async () => {
      const file = picker.files[0];
      if (!file) throw new Error("Wähle die Backup-Datei aus.");
      notice.textContent = "Datei wird hochgeladen …";
      const result = await api(base + "/upload", {method:"POST", headers:{"Content-Type":"application/octet-stream"},
        body:file, timeout:900000});
      await load();
      inspectArchive(result.id);
    });
    const archiveRows = catalog.archives.map(item => {
      const row = element("div", "", "backup-row");
      const when = item.created_at ? stamp.format(new Date(item.created_at)) : item.id;
      const label = {upload:"Upload", automatic:"Automatisch", safety:"Sicherheitsbackup", manual:"Manuell"}[item.kind] || "Backup";
      row.append(element("strong", `${label} · ${when}`), element("p",
        [item.version, `${bytes.format(item.bytes / 1024 ** 2)} MiB`, item.encrypted ? "Verschlüsselt" : "Ohne Passwort"]
          .filter(Boolean).join(" · "), "backup-meta"), actions(
        button("Inhalt und Prüfung", () => {
          inspectArchive(item.id);
        }),
        button("Herunterladen", async () => {
          const result = await request(`/archives/${item.id}/ticket`, "POST");
          const url = new URL(`./api/v1/${base}/download/${result.ticket}`, document.baseURI);
          download(`trc-${item.id}.trcb`, url);
        }),
        button("Löschen", async () => {
          if (window.confirm("Diese lokale Sicherung endgültig löschen?")) {
            await api(`${base}/archives/${item.id}`, {method:"DELETE"});
            await load();
          }
        })
      ));
      return row;
    });
    return card("Lokale Backups", field("Backup-Datei", picker), actions(upload),
      ...(archiveRows.length ? archiveRows : [element("p", "Es sind noch keine lokalen Backups vorhanden.", "backup-meta")]));
  }

  function inspectArchive(id) {
    const password = input("password");
    const safety = input("password");
    const passwordField = field("Passwort der Sicherung",password);
    const safetyField = field("Passwort für das Sicherheitsbackup",safety);
    const route = `/archives/${id}`;
    let archive, selection, plan, report;
    setupWizard.open({title:"Backup prüfen und wiederherstellen",finishLabel:"Wiederherstellung bestätigen",
      onClose:()=>{password.value=safety.value="";},steps:[
      {title:"Sicherung öffnen",description:"Gib bei einer verschlüsselten Datei das zugehörige Passwort ein.",
       fields:({announce})=>{report=announce;return [passwordField];},nextLabel:"Backup prüfen",
       validate:async()=>{
         archive = await task(route+"/inspect",{password:password.value},report);
         selection = setter(archive.areas,archive.areas,archive.incompatible);
         plan = undefined;
       }},
      {title:"Inhalt und Kompatibilität",description:"Wähle, welche Datenbereiche übernommen werden sollen.",
       fields:()=>{
         const yaml = button("Supervisor-YAML herunterladen",async()=>{
           const result = await request(route+"/supervisor","POST",{password:password.value});
           const url = URL.createObjectURL(new Blob([result.yaml],{type:"application/yaml"}));
           download("trc-supervisor-optionen.yaml",url);
           setTimeout(()=>URL.revokeObjectURL(url),2000);
         });
         const list = element("ul");
         list.append(...Object.entries(archive.counts).map(([name,count])=>element("li",`${name} · ${count}`)));
         return [element("p",`${archive.channel.toUpperCase()} ${archive.version} → ${catalog.channel.toUpperCase()} ${catalog.version}`),
           element("p",`PostgreSQL ${archive.schema.postgres_major} · SQLite-Schema ${archive.schema.sqlite}`),list,selection.fields,
           ...(archive.areas.includes("supervisor")&&!archive.incompatible.supervisor?[yaml]:[])];
       },validate:()=>{if (!selection.values().length) throw new Error("Wähle einen kompatiblen Bereich.");}},
      {title:"Sicherheitsbackup und Migrationsprüfung",description:"TRC prüft die gewählten Daten und sichert den bisherigen Zielstand.",
       fields:({announce})=>{report=announce;return [safetyField];},nextLabel:"Wiederherstellung vorbereiten",
       validate:async()=>{
         if (safety.value.length < 12) throw new Error("Das Sicherheitsbackup benötigt ein Passwort mit mindestens 12 Zeichen.");
         plan = await task(route+"/prepare",{password:password.value,safety_password:safety.value,areas:selection.values()},report);
       }},
      {title:"Übernahme bestätigen",description:"Mit deiner Bestätigung werden die ausgewählten Datenbereiche ersetzt.",
       fields:({announce})=>{
         report=announce;
         const changes = element("ul");
         changes.append(...plan.changes.map(change=>element("li",change)));
         return [element("p",plan.areas.map(key=>catalog.areas[key] || key).join(" · ")),changes,
           element("p",`Sicherheitsbackup · ${plan.safety}`,"backup-meta")];
       }},
      ],finish:async()=>{
        const restored=await task(route+"/restore",{password:password.value,safety_password:safety.value,code:plan.code},report);
        if (restored.browser?.theme) {
          localStorage.setItem("trc-theme",restored.browser.theme);
          document.documentElement.dataset.theme=restored.browser.theme;
          byId("ui-theme").value=restored.browser.theme;
        }
        if (restored.browser?.sidebar) localStorage.setItem("trc-sidebar",restored.browser.sidebar);
        await load();
        notice.textContent=restored.projection_pending ?
           "Daten wiederhergestellt. Der Suchindex wird im Hintergrund abgeglichen." : "Daten wiederhergestellt.";
      }});
  }

  function scheduledCard() {
    const cfg = catalog.schedule;
    const enabled = input("checkbox");
    enabled.checked = cfg.enabled;
    const frequency = select({daily:"Täglich", weekly:"Wöchentlich", monthly:"Monatlich", interval:"Eigenes Stundenintervall"}, cfg.frequency);
    const hour = input("time", `${String(cfg.hour).padStart(2, "0")}:${String(cfg.minute).padStart(2, "0")}`);
    const timezone = input("text", cfg.timezone);
    const weekday = select({0:"Montag",1:"Dienstag",2:"Mittwoch",3:"Donnerstag",4:"Freitag",5:"Samstag",6:"Sonntag"}, cfg.weekday);
    const day = input("number", cfg.day);
    const hours = input("number", cfg.interval_hours);
    const days = input("number", cfg.keep_days);
    const count = input("number", cfg.max_backups);
    const password = input("password");
    const target = select(catalog.shared ? {local:"Lokaler Speicher", shared:"Lokaler Speicher und App-Freigabe"} :
      {local:"Lokaler Speicher"}, cfg.target);
    const selection = setter(Object.keys(catalog.areas), cfg.areas);
    const week = field("Wochentag", weekday);
    const month = field("Monatstag (1–28)", day);
    const interval = field("Stunden zwischen Sicherungen", hours);
    const timing = actions(field("Uhrzeit", hour), field("Zeitzone", timezone));
    function setVisibility() {
      week.hidden = frequency.value !== "weekly";
      month.hidden = frequency.value !== "monthly";
      interval.hidden = frequency.value !== "interval";
      timing.hidden = frequency.value === "interval";
    }
    frequency.addEventListener("change", setVisibility);
    setVisibility();
    const enabledField = field("Zeitplan aktivieren",enabled);
    const frequencyField = field("Häufigkeit",frequency);
    const keep = field("Aufbewahrung in Tagen",days);
    const limit = field("Maximale Anzahl",count);
    const targetField = field("Speicherziel",target);
    const keyField = field("Passwort für automatische Sicherungen",password);
    const launch=button("Zeitplan einrichten",()=>setupWizard.open({
      title:"Automatische Sicherungen",finishLabel:"Zeitplan speichern",onClose:()=>{password.value="";},steps:[
      {title:"Zeitpunkt",description:"Wann soll TRC Sicherungen erstellen?",fields:()=>[frequencyField,timing,week,month,interval]},
      {title:"Umfang und Ziel",description:"Wähle Datenbereiche, Aufbewahrung und Speicherort.",
       fields:()=>[selection.fields,keep,limit,targetField,keyField]},
      {title:"Zeitplan übernehmen",description:"Aktiviere den Zeitplan, wenn TRC automatisch sichern soll.",
       fields:()=>[enabledField,element("p",frequency.options[frequency.selectedIndex].textContent+" · "+days.value+" Tage")]},
      ],finish:async()=>{
        const [h,m]=hour.value.split(":").map(Number);
        await request("/schedule","PUT",{password:password.value,
          schedule:{enabled:enabled.checked,frequency:frequency.value,hour:h,minute:m,timezone:timezone.value,
            weekday:Number(weekday.value),day:Number(day.value),interval_hours:Number(hours.value),
            keep_days:Number(days.value),max_backups:Number(count.value),target:target.value,areas:selection.values()}});
        await load();
        notice.textContent="Zeitplan gespeichert.";
      }}));
    return card("Automatische Sicherungen",element("p",cfg.enabled?"Zeitplan aktiv":"Zeitplan deaktiviert"),actions(launch));
  }

  function recent() {
    return card("Letzte Vorgänge", ...catalog.jobs.map(job => {
      const label = {create:"Backup", inspect:"Prüfung", prepare:"Vorschau", restore:"Wiederherstellung", automatic:"Zeitplan"}[job.purpose];
      return element("p", `${label || "Vorgang"} · ${stamp.format(new Date(job.updated_at))} · ${job.message}`, "backup-row");
    }));
  }

  function render() {
    view.replaceChildren(archivesCard(),
      createCard(), scheduledCard(), catalog.jobs.length ? recent() : "");
  }

  async function load() {
    const sessionId = generation;
    try {
      const result = await api(base);
      if (sessionId !== generation) return;
      catalog = result;
      render();
    } catch (error) {
      if (sessionId === generation) notice.textContent = error.message;
    }
  }

  window.trcBackup = {load, reset() {
    generation++;
    active = catalog = undefined;
    view.replaceChildren();
    notice.textContent = "";
  }};
})();
