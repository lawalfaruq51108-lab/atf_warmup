(() => {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Ticking an item: show the change instantly, let the tick draw, then save.
  document.addEventListener("click", (e) => {
    const btn = e.target.closest(".check");
    if (!btn || !btn.form || btn.form.dataset.busy) return;
    e.preventDefault();
    btn.form.dataset.busy = "1";
    const on = btn.getAttribute("aria-checked") !== "true";
    btn.setAttribute("aria-checked", on);
    btn.closest(".item")?.classList.toggle("is-done", on);
    setTimeout(() => btn.form.submit(), reduce ? 0 : 260);
  });

  // Disable the submit button while a form is sending.
  document.addEventListener("submit", (e) => {
    const form = e.target;
    const btn = form.querySelector('button[type="submit"]');
    if (!btn || form.dataset.busy) return;
    form.dataset.busy = "1";
    setTimeout(() => { btn.disabled = true; btn.dataset.loading = "1"; }, 0);
  });

  // Coming back via the browser's Back button: reset any stuck buttons.
  addEventListener("pageshow", () => {
    document.querySelectorAll("[data-busy]").forEach((f) => delete f.dataset.busy);
    document.querySelectorAll("button[data-loading]").forEach((b) => { b.disabled = false; delete b.dataset.loading; });
  });

  // Inline editors: focus the field when opened, Escape closes.
  document.addEventListener("toggle", (e) => {
    const d = e.target;
    if (d.matches?.("details.edit") && d.open) {
      const input = d.querySelector("input:not([type=hidden])");
      if (input) { input.focus(); input.select(); }
    }
  }, true);
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    const d = document.querySelector("details.edit[open]");
    if (d) { d.open = false; d.querySelector("summary").focus(); }
  });
})();
