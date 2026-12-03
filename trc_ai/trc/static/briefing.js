(() => {
  const panel = byId("briefing-view");
  const notice = byId("briefing-status");
  const zone = Intl.DateTimeFormat().resolvedOptions().timeZone || "Europe/Vienna";
  const dates = new Intl.DateTimeFormat("de-DE", {dateStyle:"full", timeZone:"UTC"});
  const clock = new Intl.DateTimeFormat("de-DE", {hour:"2-digit", minute:"2-digit", timeZone:zone});
  const stamps = new Intl.DateTimeFormat("de-DE", {dateStyle:"short", timeStyle:"short", timeZone:zone});
  const formatDay = (day) => dates.format(new Date(day + "T12:00:00Z"));
  const stamp = (value) => value && Number.isFinite(Date.parse(value)) ? stamps.format(new Date(value)) : "";
  const time = (value) => value && value.length > 10 && Number.isFinite(Date.parse(value)) ? clock.format(new Date(value)) : "";
  const query = (params) => new URLSearchParams(params);
  const call = (path, method, data, timeout) => api(`briefing${path}`, {
    method, timeout, headers:{"Content-Type":"application/json"}, body:JSON.stringify(data),
  });
  const stateNames = {available:"Stand", stale:"Veraltet", disconnected:"Quelle nicht verbunden", unsynced:"Import noch ausstehend"};
  const draftNames = {draft:"Zur Freigabe", sending:"Wird gesendet", sent:"Gesendet", rejected:"Versand abgelehnt", uncertain:"Versandstatus unklar"};
  let generation = 0;
  let mailRequest = 0;
  let summaryRequest = 0;
  let refreshRequest = 0;
  let openTab = "today";
  let data;
  let planData;
  let day = "";
  let summary = "";
  let filter = "all";
  let search = "";
  let selected = null;
  let fullText;
  let editing = null;

  function el(tag, value = "", css = "") {
    const node = document.createElement(tag);
    if (css) node.className = css;
    node.textContent = value;
    return node;
  }

  function button(label, run, css = "briefing-secondary") {
    const node = el("button", label, css);
    node.type = "button";
    node.addEventListener("click", run);
    return node;
  }

  function group(css, ...nodes) {
    const node = el("div", "", css);
    node.append(...nodes);
    return node;
  }

  function card(title, ...nodes) {
    const node = el("section", "", "briefing-card");
    node.append(el("h3", title), ...nodes);
    return node;
  }

  function heading(title, sub = "") {
    return group("briefing-heading", el("h2", title), el("p", sub, "briefing-muted"));
  }

  function row(title, details = "", tail = null, url = "") {
    const label = el(url ? "a" : "strong", title);
    if (url) {
      label.href = url;
      label.target = "_blank";
      label.rel = "noopener noreferrer";
    }
    const column = group("", label);
    if (details) column.append(el("p", details, "briefing-muted"));
    const node = group("briefing-row", column);
    if (tail) node.append(tail);
    return node;
  }

  function empty(label) {
    return el("p", label, "briefing-muted");
  }

  function source(area, snapshot = data) {
    const current = snapshot.sources[area];
    const label = stateNames[current.state];
    return empty([label, stamp(current.updated_at)].filter(Boolean).join(" · "));
  }

  function listCard(title, items, none, area) {
    const node = card(title, ...(items.length ? items : [empty(none)]));
    if (area) node.append(source(area));
    return node;
  }

  function selectTab(tab) {
    openTab = tab;
    editing = null;
    summaryRequest++;
    notice.textContent = "";
    for (const action of document.querySelectorAll("[data-briefing-tab]")) {
      action.setAttribute("aria-pressed", String(action.dataset.briefingTab === tab));
    }
    render();
    if (!data || (tab === "plan" && !planData)) void load();
  }

  function overviewDate() {
    return query(openTab === "plan" && day ? {timezone:zone, day} : {timezone:zone});
  }

  async function load() {
    const sessionId = generation;
    const attempt = ++refreshRequest;
    const planning = openTab === "plan";
    const refresh = byId("briefing-refresh");
    refresh.disabled = true;
    try {
      const result = await api(`briefing?${overviewDate()}`);
      if (sessionId !== generation || attempt !== refreshRequest) return;
      if (planning) planData = result;
      else data = result;
      editing = null;
      render();
    } catch (error) {
      if (sessionId === generation && attempt === refreshRequest) notice.textContent = error.message;
    } finally {
      if (sessionId === generation && attempt === refreshRequest) refresh.disabled = false;
    }
  }

  async function action(control, work, onSuccess) {
    const sessionId = generation;
    control.disabled = true;
    notice.textContent = "";
    try {
      const result = await work();
      if (sessionId === generation && control.isConnected) onSuccess(result);
    } catch (error) {
      if (sessionId === generation && control.isConnected) notice.textContent = error.message;
    } finally {
      if (sessionId === generation) control.disabled = false;
    }
  }

  function appointment(item) {
    const start = time(item.start);
    const end = time(item.end);
    return row(item.title || "Termin ohne Titel", item.summary,
      el("time", start ? [start, end].filter(Boolean).join("–") : "Ganztägig"), item.url);
  }

  function profilePicker() {
    const choice = el("select");
    choice.setAttribute("aria-label", "Assistent");
    for (const profile of ["jarvis", "friday"]) {
      const option = el("option", profile.toUpperCase());
      option.value = profile;
      choice.append(option);
    }
    return choice;
  }

  function tasksCard() {
    return listCard("Offene Aufgaben", data.tasks.map((item) => row(item.title || "Aufgabe ohne Titel",
      item.due ? `Fällig am ${item.due.slice(0, 10)}` : item.summary, null, item.url)),
      "Es liegen keine importierten offenen Aufgaben vor.", "tasks");
  }

  function projectsCard(limit) {
    return listCard("Gemeinsame Projekte", data.projects.slice(0, limit).map((item) => row(item.title, stamp(item.updated_at))),
      "Im gemeinsamen Projektordner liegen keine indexierten Projektdateien vor.");
  }

  function newsCard(limit) {
    return listCard("Nachrichten", data.news.slice(0, limit).map((item) => row(item.title || "Eintrag ohne Titel",
      [item.summary, stamp(item.updated_at), item.source].filter(Boolean).join(" · "), null, item.url)),
      "Keine importierten Nachrichten.", "news");
  }

  function marketCard(limit) {
    const prices = data.markets.slice(0, limit).map((item) => row(item.title,
      [item.quote.source, stamp(item.observed_at), item.stale ? "Veraltet" : ""].filter(Boolean).join(" · "),
      el("span", `${bytes.format(item.price)} ${item.quote.currency} / ${item.quote.unit}`, "briefing-badge")));
    return listCard("Marktdaten", prices, "Keine importierten Kurse für die beobachteten Werte.", "market-prices");
  }

  function today() {
    const todayLabel = formatDay(data.day);
    const upcoming = data.calendar.filter((item) => item.day === data.day);
    const pending = data.drafts.filter((item) => item.state === "draft");
    const profile = profilePicker();
    const text = el("p", summary, "briefing-mailbody");
    text.hidden = !summary;
    const generate = button("Tag zusammenfassen", () => {
      const request = ++summaryRequest;
      return action(generate, () => call("/text", "POST", {profile:profile.value, day:data.day, timezone:zone}, 55000), (result) => {
        if (request !== summaryRequest) return;
        summary = result.text;
        text.textContent = summary;
        text.hidden = false;
      });
    });
    const attention = card("Wartet auf dich",
      row(`${pending.length} Entwürfe zur Freigabe`, "", button("Ansehen", () => selectTab("waiting"))),
      row(data.important_mail.length === 1 ? "1 wichtige E-Mail" :
        `${data.important_mail.length === 5 ? "Mindestens " : ""}${data.important_mail.length} wichtige E-Mails`, "",
        button("Zur Inbox", () => { filter = "important"; selected = null; selectTab("inbox"); })));
    return group("", heading("Heute", todayLabel), group("briefing-layout",
      group("briefing-stack",
        listCard("Termine", upcoming.map(appointment), "Für diesen Tag liegen keine importierten Termine vor.", "calendar"),
        tasksCard(), newsCard(3)),
      group("briefing-stack", attention, card("Tageszusammenfassung", group("briefing-actions", profile, generate), text),
        listCard("Die nächsten Tage", data.calendar.filter((item) => item.day !== data.day).slice(0, 4).map(
          (item) => row(item.title, formatDay(item.day), el("time", time(item.start) || "Ganztägig"), item.url)),
          "Keine weiteren importierten Termine in dieser Woche."),
        marketCard(3))));
  }

  function plan() {
    const picker = el("input");
    picker.type = "date";
    const currentPlan = planData || data;
    picker.value = currentPlan.day;
    picker.min = "1970-01-02";
    picker.max = "9999-12-24";
    picker.setAttribute("aria-label", "Startdatum");
    picker.addEventListener("change", () => {
      if (!picker.value || !picker.checkValidity()) return;
      day = picker.value;
      void load();
    });
    const days = Array.from({length:7}, (_, index) => {
      const current = new Date(currentPlan.day + "T12:00:00Z");
      current.setUTCDate(current.getUTCDate() + index);
      const key = current.toISOString().slice(0, 10);
      return listCard(formatDay(key), currentPlan.calendar.filter((item) => item.day === key).map(appointment), "Keine importierten Termine.");
    });
    const goToday = button("Zu heute", () => { day = ""; void load(); });
    return group("briefing-stack", heading("Planung"), group("briefing-tools", picker, goToday), group("briefing-plan", ...days),
      source("calendar", currentPlan), ...(data ? [group("briefing-layout", tasksCard(), projectsCard(20))] : []));
  }

  function overview() {
    const entries = (items) => items.map((item) => row(item.title || "Eintrag ohne Titel",
      [item.summary, stamp(item.updated_at), item.source].filter(Boolean).join(" · "), null, item.url));
    return group("", heading("Übersicht"), group("briefing-layout",
      group("briefing-stack", newsCard(8), listCard("Berichte", entries(data.reports), "Keine importierten Berichte.", "reports")),
      group("briefing-stack", marketCard(4), projectsCard(20))));
  }

  function waiting() {
    const create = button("Neue E-Mail", () => {
      editing = {recipient:"", subject:"", body:"", source:"", message_id:""};
      render();
    });
    const pending = data.drafts.map((item) => row(item.subject,
      [item.recipient, draftNames[item.state], stamp(item.updated_at)].filter(Boolean).join(" · "),
      item.state === "draft" ? button("Entwurf öffnen", () => { editing = item; render(); }) : null));
    const jobs = data.failed_jobs.map((job) => row(
      `Hintergrundauftrag ${job.id.slice(0, 8)}`, `${job.profile.toUpperCase()} · ${stamp(job.updated_at)}`));
    const area = group("briefing-stack",
      listCard("Entwürfe und Versandstatus", pending, "Keine Entwürfe vorhanden."),
      listCard("Fehlgeschlagene Hintergrundaufträge", jobs, "Keine fehlgeschlagenen Hintergrundaufträge."));
    if (editing) area.prepend(card("E-Mail-Entwurf", editor(editing)));
    return group("", heading("Wartet auf dich"), group("briefing-tools", create), area);
  }

  function preview(item, send) {
    const dialog = el("dialog", "", "briefing-preview");
    const title = el("h3", "Versand bestätigen");
    title.id = "briefing-confirm-title";
    dialog.setAttribute("aria-labelledby", title.id);
    const cancel = button("Abbrechen", () => dialog.close());
    cancel.autofocus = true;
    const confirm = button("Jetzt senden", () => { dialog.close(); send(); }, "");
    dialog.append(title, empty(`An ${item.recipient}`), el("strong", item.subject),
      el("p", item.body, "briefing-mailbody"), group("briefing-actions", cancel, confirm));
    dialog.addEventListener("close", () => dialog.remove(), {once:true});
    panel.append(dialog);
    dialog.showModal();
  }

  function editor(item) {
    const form = el("form", "", "briefing-editor");
    function field(name, value, type, limit) {
      const label = el("label", name);
      const input = el(type === "textarea" ? "textarea" : "input");
      if (type !== "textarea") input.type = type;
      else input.rows = 7;
      input.value = value;
      input.maxLength = limit;
      input.required = true;
      label.append(input);
      form.append(label);
      return input;
    }
    const recipient = field("Empfänger", item.recipient, "email", 254);
    const subject = field("Betreff", item.subject, "text", 150);
    const body = field("Nachricht", item.body, "textarea", 12000);
    const save = el("button", "Entwurf speichern");
    save.type = "submit";
    const controls = group("briefing-actions", save);
    const close = button("Schließen", () => { editing = null; render(); });
    controls.append(close);
    form.append(controls);
    const exact = () => recipient.value.trim() === item.recipient &&
      subject.value.trim() === item.subject && body.value.trim() === item.body;
    if (item.id) {
      const path = `/drafts/${item.id}`;
      const send = button("Versand prüfen", () => {
        preview(item, () => action(send, () => call(`${path}/send`, "POST", {revision:item.revision, confirmed:true}, 33000),
          (result) => { notice.textContent = draftNames[result.state]; void load(); }));
      });
      const dismiss = button("Entwurf verwerfen", () => action(dismiss,
        () => call(`${path}/dismiss`, "POST", {revision:item.revision}), () => void load()));
      const sync = () => { send.disabled = !data.can_send || !exact(); };
      form.addEventListener("input", sync);
      sync();
      controls.append(send, dismiss);
      if (!data.can_send) form.append(empty("Für den Versand fehlt die authentifizierte n8n-Verbindung."));
      else form.append(empty("Speichere Änderungen vor der Versandfreigabe."));
    }
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const values = {recipient:recipient.value, subject:subject.value, body:body.value,
        source:item.source, message_id:item.message_id, revision:item.revision ?? null};
      void action(save, () => call(item.id ? `/drafts/${item.id}` : "/drafts", item.id ? "PUT" : "POST", values), (result) => {
        data.drafts = [result, ...data.drafts.filter((draft) => draft.id !== result.id)];
        editing = result;
        notice.textContent = "Entwurf gespeichert.";
        render();
      });
    });
    return form;
  }

  function mailPath(item) {
    return `/mail/${encodeURIComponent(item.source)}/${encodeURIComponent(item.id)}`;
  }

  function mailDetail(item, target) {
    const header = heading(item.title, [item.from, stamp(item.received_at)].filter(Boolean).join(" · "));
    const cached = fullText?.path === mailPath(item) ? fullText.text : undefined;
    const body = el("p", cached ?? (item.snippet || "Kein Nachrichtenauszug importiert."), "briefing-mailbody");
    const back = button("Zurück zur Inbox", () => { selected = null; render(); }, "briefing-secondary briefing-detail-back");
    const rowActions = group("briefing-actions");
    if (item.can_read && cached === undefined) {
      const read = button("Volltext laden", () => action(read, () => call(mailPath(item) + "?full=true", "GET"), (result) => {
        body.textContent = result.body || "Der bereitgestellte Nachrichtentext ist leer.";
        fullText = {path:mailPath(item), text:body.textContent};
        read.hidden = true;
      }));
      rowActions.append(read);
    }
    const pending = data.drafts.find((entry) => entry.state === "draft" && entry.source === item.source && entry.message_id === item.id);
    function reply(text = "") {
      editing = pending || {recipient:item.address, subject:/^re:/i.test(item.title) ? item.title : `Re: ${item.title}`.slice(0, 150),
        body:text.slice(0, 12000), source:item.source, message_id:item.id};
      render();
    }
    rowActions.append(button(pending ? "Entwurf öffnen" : "Antwort schreiben", () => reply()));
    if (item.snippet && !pending && !editing) {
      const profile = profilePicker();
      const suggest = button("Antwort vorschlagen", () => action(suggest,
        () => call("/text", "POST", {profile:profile.value, source:item.source, message_id:item.id, timezone:zone}, 55000),
        (result) => reply(result.text)));
      rowActions.append(profile, suggest);
    }
    const done = button(item.done ? "Wieder öffnen" : "Erledigt", () => action(done,
      () => call(`${mailPath(item)}/done?value=${!item.done}`, "POST"), () => {
        selected = null;
        void load();
      }));
    rowActions.append(done);
    target.replaceChildren(back, header, body, rowActions);
    if (editing && editing.source === item.source && editing.message_id === item.id) target.append(editor(editing));
  }

  function inbox() {
    const controls = el("form", "", "briefing-tools");
    const searchField = el("input");
    searchField.type = "search";
    searchField.placeholder = "E-Mails suchen";
    searchField.setAttribute("aria-label", "E-Mails suchen");
    searchField.maxLength = 120;
    searchField.value = search;
    const select = el("select");
    select.setAttribute("aria-label", "Posteingang filtern");
    for (const [value, label] of Object.entries({all:"Offen", unread:"Ungelesen", important:"Wichtig", done:"Erledigt"})) {
      const option = el("option", label);
      option.value = value;
      select.append(option);
    }
    select.value = filter;
    const submit = el("button", "Suchen", "briefing-secondary");
    controls.append(searchField, select, submit);
    const list = group("briefing-list", empty("E-Mails werden geladen …"));
    const detail = card("E-Mail", empty("Wähle eine Nachricht aus."));
    async function open(item) {
      const attempt = ++mailRequest;
      selected = item;
      for (const option of list.querySelectorAll("button")) {
        option.setAttribute("aria-pressed", String(option.dataset.mail === mailPath(item)));
      }
      detail.dataset.messageOpen = "true";
      detail.replaceChildren(empty("E-Mail wird geladen …"));
      try {
        const response = await call(mailPath(item), "GET");
        if (attempt === mailRequest && detail.isConnected) mailDetail(response, detail);
      } catch (error) {
        if (attempt === mailRequest && detail.isConnected) {
          const back = button("Zurück zur Inbox", () => { selected = null; render(); });
          detail.replaceChildren(back, empty(error.message));
        }
      }
    }
    async function fetchMail() {
      try {
        const result = await api(`briefing/mail?${query({q:search, select:filter})}`);
        if (!list.isConnected) return;
        list.replaceChildren(...result.map((item) => {
          const option = button("", () => { editing = null; void open(item); }, "briefing-message");
          option.dataset.mail = mailPath(item);
          option.setAttribute("aria-pressed", "false");
          option.append(el("span", item.title, "briefing-mail-subject"),
            el("span", [item.from, item.unread ? "Ungelesen" : "", stamp(item.received_at)].filter(Boolean).join(" · "), "briefing-meta"),
            el("span", item.snippet, "briefing-muted"));
          return option;
        }));
        if (!result.length) list.append(empty("Keine importierten E-Mails für diese Auswahl."));
        if (selected) void open(selected);
      } catch (error) {
        if (list.isConnected) list.replaceChildren(empty(error.message));
      }
    }
    const changeFilters = () => {
      search = searchField.value.trim();
      filter = select.value;
      selected = null;
      editing = null;
      render();
    };
    controls.addEventListener("submit", (event) => { event.preventDefault(); changeFilters(); });
    select.addEventListener("change", changeFilters);
    void fetchMail();
    return group("", heading("Inbox", "Gmail"), group("briefing-inbox", card("Posteingang", controls, list, source("emails")), detail));
  }

  function render() {
    if (!data && openTab !== "plan") return;
    if (!data && !planData) return;
    const views = {today, inbox, waiting, plan, overview};
    panel.replaceChildren(views[openTab]());
  }

  document.querySelectorAll("[data-briefing-tab]").forEach((tab) => tab.addEventListener("click", () => selectTab(tab.dataset.briefingTab)));
  byId("briefing-refresh").addEventListener("click", () => { notice.textContent = ""; void load(); });
  window.briefing = {load, reset() {
    generation++;
    data = undefined;
    planData = undefined;
    day = "";
    summary = "";
    search = "";
    filter = "all";
    selected = null;
    fullText = undefined;
    openTab = "today";
    for (const tab of document.querySelectorAll("[data-briefing-tab]")) {
      tab.setAttribute("aria-pressed", String(tab.dataset.briefingTab === openTab));
    }
    notice.textContent = "";
    panel.replaceChildren();
    byId("briefing-refresh").disabled = false;
  }};
})();
