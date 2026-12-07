/* Shared setup dialog for integrations and multi-step administration. */
(() => {
  let current;
  const make = (tag, text = "") => {
    const node = document.createElement(tag);
    node.textContent = text;
    return node;
  };
  function button(label, variant = "secondary") {
    const node = make("button", label);
    node.type = "button";
    node.className = "admin-button " + variant;
    return node;
  }

  function open({title, steps, finish, finishLabel = "Speichern", alternate, onClose}) {
    current?.close();
    const previous = document.activeElement;
    const dialog = make("dialog");
    dialog.className = "admin-wizard";
    const name = make("h2", title);
    name.id = "wizard-title";
    dialog.setAttribute("aria-labelledby", name.id);
    const progress = make("progress");
    const count = make("p");
    count.className = "wizard-count";
    progress.setAttribute("aria-label", "Einrichtungsfortschritt");
    const header = make("header");
    header.append(name, count, progress);
    const form = make("form");
    const content = make("div");
    content.className = "wizard-content";
    const stepHeader = make("h3");
    stepHeader.tabIndex = -1;
    const description = make("p");
    description.className = "hint";
    const fields = make("div");
    fields.className = "wizard-fields";
    const status = make("p");
    status.setAttribute("role", "status");
    content.append(stepHeader, description, fields, status);
    const controls = make("footer");
    const cancel = button("Abbrechen", "neutral");
    const back = button("Zurück");
    const next = button("Weiter", "primary");
    next.type = "submit";
    const other = button(alternate?.label || "");
    controls.append(cancel, back, other, next);
    form.append(content, controls);
    dialog.append(header, form);
    document.body.append(dialog);

    let index = 0, pending = false, committing = false, serial = 0;
    const criteria = () => steps.filter(step => !step.when || step.when());
    const announce = (value) => { if (dialog.open) status.textContent = value; };
    const close = () => { if (!committing && dialog.open) dialog.close(); };
    current = {close};
    cancel.addEventListener("click", close);
    dialog.addEventListener("cancel", event => {
      event.preventDefault();
      close();
    });
    dialog.addEventListener("close", () => {
      serial++;
      if (current?.close === close) current = null;
      dialog.remove();
      onClose?.();
      if (previous?.isConnected && !previous.closest("[hidden]")) previous.focus();
    }, {once:true});

    function render() {
      const flow = criteria();
      const step = flow[index];
      const last = index === flow.length - 1;
      count.textContent = `Schritt ${index + 1} von ${flow.length}`;
      progress.max = flow.length;
      progress.value = index + 1;
      stepHeader.textContent = step.title;
      description.textContent = step.description;
      fields.replaceChildren(...step.fields({announce, button}));
      status.textContent = "";
      back.hidden = index === 0;
      next.textContent = last ? finishLabel : (step.nextLabel || "Weiter");
      other.hidden = !last || !alternate || (alternate.when && !alternate.when());
      stepHeader.focus();
      content.scrollTop = 0;
    }

    async function advance(useAlternate = false) {
      if (pending || !form.reportValidity()) return;
      const attempt = ++serial;
      const flow = criteria();
      const step = flow[index];
      const last = index === flow.length - 1;
      pending = true;
      committing = last;
      for (const control of [back, next, other]) control.disabled = true;
      cancel.disabled = committing;
      announce(step.working || (last ? "Wird gespeichert …" : ""));
      try {
        await step.validate?.();
        if (!dialog.open || attempt !== serial) return;
        if (last) {
          await (useAlternate ? alternate.run : finish)();
          committing = false;
          close();
        } else {
          index++;
          render();
        }
      } catch (error) {
        announce(error.message);
      } finally {
        pending = committing = false;
        for (const control of [back, next, other, cancel]) control.disabled = false;
      }
    }

    back.addEventListener("click", () => { if (!pending) { index--; render(); } });
    form.addEventListener("submit", event => { event.preventDefault(); void advance(); });
    other.addEventListener("click", () => void advance(true));
    dialog.showModal();
    render();
  }

  window.setupWizard = {open, button, close: () => current?.close()};
})();
