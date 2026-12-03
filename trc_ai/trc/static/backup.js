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
  let timer;
  let inspected;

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

  async function follow(route, command, onDone) {
    if (active) throw new Error("Ein Backup-Vorgang läuft bereits.");
    const start = await request(route, "POST", command);
    const sessionId = generation;
    active = start.job;
    async function tick() {
      if (sessionId !== generation) return;
      try {
        const job = await api(`${base}/jobs/${start.job}`);
        if (sessionId !== generation) return;
        notice.textContent = job.message;
        if (job.state === "queued" || job.state === "running") {
          timer = setTimeout(tick, 1200);
          return;
        }
        active = undefined;
        if (job.state === "done") await onDone(job.result);
      } catch (error) {
        if (sessionId === generation) {
          notice.textContent = error.message;
          timer = setTimeout(tick, 2500);
        }
      }
    }
    notice.textContent = "Vorgang gestartet …";
    void tick();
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
    const create = button("Backup erstellen", () => {
      const browser = Object.fromEntries([["theme", "trc-theme"], ["sidebar", "trc-sidebar"]]
        .map(([key, name]) => [key, localStorage.getItem(name)]).filter(([, value]) => value));
      const key = password.value;
      password.value = "";
      return follow("/create", {areas:selection.values(), secrets:secrets.checked, password:key, browser},
        async () => { await load(); notice.textContent = "Backup erstellt."; });
    });
    return card("Backup erstellen", field("Sicherungsvorlage", template), selection.fields,
      field("Zugangsdaten ausdrücklich einschließen", secrets),
      field("Backup-Passwort", password),
      element("p", "Vertrauliche Bereiche benötigen ein Passwort mit mindestens 12 Zeichen.", "backup-meta"),
      actions(create));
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
      inspected = result.id;
      await load();
      byId("backup-inspection").scrollIntoView({block:"start"});
      notice.textContent = "Datei bereit zur Prüfung.";
    });
    const archiveRows = catalog.archives.map(item => {
      const row = element("div", "", "backup-row");
      const when = item.created_at ? stamp.format(new Date(item.created_at)) : item.id;
      const label = {upload:"Upload", automatic:"Automatisch", safety:"Sicherheitsbackup", manual:"Manuell"}[item.kind] || "Backup";
      row.append(element("strong", `${label} · ${when}`), element("p",
        [item.version, `${bytes.format(item.bytes / 1024 ** 2)} MiB`, item.encrypted ? "Verschlüsselt" : "Ohne Passwort"]
          .filter(Boolean).join(" · "), "backup-meta"), actions(
        button("Inhalt und Prüfung", () => {
          inspected = item.id;
          render();
          byId("backup-inspection").scrollIntoView({block:"start"});
        }),
        button("Herunterladen", async () => {
          const result = await request(`/archives/${item.id}/ticket`, "POST");
          const url = new URL(`./api/v1/${base}/download/${result.ticket}`, document.baseURI);
          download(`trc-${item.id}.trcb`, url);
        }),
        button("Löschen", async () => {
          if (window.confirm("Diese lokale Sicherung endgültig löschen?")) {
            await api(`${base}/archives/${item.id}`, {method:"DELETE"});
            if (inspected === item.id) inspected = undefined;
            await load();
          }
        })
      ));
      return row;
    });
    return card("Lokale Backups", field("Backup-Datei", picker), actions(upload),
      ...(archiveRows.length ? archiveRows : [element("p", "Es sind noch keine lokalen Backups vorhanden.", "backup-meta")]));
  }

  function inspectionCard(id) {
    const node = card("Backup-Inhalt und Wiederherstellung");
    node.id = "backup-inspection";
    const password = input("password");
    const output = element("div");
    const route = `/archives/${id}`;
    const inspect = button("Backup prüfen", () => follow(route + "/inspect", {password:password.value},
      async (result) => showReport(result)));
    node.append(field("Passwort der hochgeladenen oder gespeicherten Sicherung", password), actions(inspect), output);

    function showReport(result) {
      const safety = input("password");
      const selection = setter(result.areas, result.areas, result.incompatible);
      const review = element("div");
      const counts = Object.entries(result.counts).map(([name, count]) => element("li", `${name} · ${count}`));
      const list = element("ul");
      list.append(...counts);
      const prepare = button("Wiederherstellung vorbereiten", () => follow(route + "/prepare",
        {password:password.value, safety_password:safety.value, areas:selection.values()}, async (plan) => {
          const changes = element("ul");
          changes.append(...plan.changes.map(change => element("li", change)));
          const approve = button("Ausgewählte Daten wiederherstellen", async () => {
            if (!window.confirm("Die ausgewählten lokalen Datenbereiche mit dieser geprüften Sicherung ersetzen?")) return;
            const key = password.value;
            const rescue = safety.value;
            password.value = "";
            safety.value = "";
            await follow(route + "/restore", {password:key, safety_password:rescue, code:plan.code},
              async (restored) => {
                if (restored.browser?.theme) {
                  localStorage.setItem("trc-theme", restored.browser.theme);
                  document.documentElement.dataset.theme = restored.browser.theme;
                  byId("ui-theme").value = restored.browser.theme;
                }
                if (restored.browser?.sidebar) localStorage.setItem("trc-sidebar", restored.browser.sidebar);
                await load();
                notice.textContent = restored.projection_pending ?
                  "Daten wiederhergestellt. Der Suchindex wird im Hintergrund abgeglichen." : "Daten wiederhergestellt.";
              });
          });
          review.replaceChildren(element("h3", "Vorschau"), changes,
            element("p", `Sicherheitsbackup abgelegt · ${plan.safety}`, "backup-meta"), actions(approve));
        }));
      const yaml = button("Supervisor-YAML herunterladen", async () => {
        const result = await request(route + "/supervisor", "POST", {password:password.value});
        const url = URL.createObjectURL(new Blob([result.yaml], {type:"application/yaml"}));
        download("trc-supervisor-optionen.yaml", url);
        setTimeout(() => URL.revokeObjectURL(url), 2000);
      });
      const heading = `${result.channel.toUpperCase()} ${result.version} · ${stamp.format(new Date(result.created_at))}`;
      output.replaceChildren(element("h3", heading), element("p", `PostgreSQL ${result.schema.postgres_major} · SQLite-Schema ${result.schema.sqlite}`),
        list, selection.fields, field("Passwort für das Sicherheitsbackup", safety),
        actions(prepare, ...(result.areas.includes("supervisor") && !result.incompatible.supervisor ? [yaml] : [])), review);
      selection.fields.addEventListener("change", () => review.replaceChildren());
    }
    return node;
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
    const save = button("Zeitplan speichern", async () => {
      const [h,m] = hour.value.split(":").map(Number);
      await request("/schedule", "PUT", {password:password.value,
        schedule:{enabled:enabled.checked, frequency:frequency.value, hour:h, minute:m, timezone:timezone.value,
          weekday:Number(weekday.value), day:Number(day.value), interval_hours:Number(hours.value),
          keep_days:Number(days.value), max_backups:Number(count.value), target:target.value, areas:selection.values()}});
      password.value = "";
      await load();
      notice.textContent = "Zeitplan gespeichert.";
    });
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
    return card("Automatische Sicherungen", field("Zeitplan aktivieren", enabled), field("Häufigkeit", frequency),
      timing, week, month, interval, selection.fields, actions(field("Aufbewahrung in Tagen", days), field("Maximale Anzahl", count)),
      field("Speicherziel", target), field("Passwort für automatische Sicherungen", password), actions(save));
  }

  function recent() {
    return card("Letzte Vorgänge", ...catalog.jobs.map(job => {
      const label = {create:"Backup", inspect:"Prüfung", prepare:"Vorschau", restore:"Wiederherstellung", automatic:"Zeitplan"}[job.purpose];
      return element("p", `${label || "Vorgang"} · ${stamp.format(new Date(job.updated_at))} · ${job.message}`, "backup-row");
    }));
  }

  function render() {
    view.replaceChildren(archivesCard(), ...(inspected ? [inspectionCard(inspected)] : []),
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
    active = inspected = catalog = undefined;
    clearTimeout(timer);
    view.replaceChildren();
    notice.textContent = "";
  }};
})();
