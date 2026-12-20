(() => {
  const root = document.documentElement;
  const key = "freelancehub.theme";
  const accountTheme = root.dataset.accountTheme;
  const system = matchMedia("(prefers-color-scheme: light)");
  let preference = accountTheme;

  function readPreference() {
    try {
      return localStorage.getItem(key);
    } catch {
      return null;
    }
  }

  function applyTheme(value) {
    preference = ["light", "dark", "system"].includes(value) ? value : "dark";
    root.dataset.theme = preference === "system" ? (system.matches ? "light" : "dark") : preference;
    const toggle = document.querySelector("#theme-toggle");
    if (toggle) {
      const dark = root.dataset.theme === "dark";
      toggle.setAttribute("aria-pressed", String(dark));
      toggle.title = dark ? "Switch to light mode" : "Switch to dark mode";
    }
  }

  function saveTheme(value) {
    applyTheme(value);
    try {
      localStorage.setItem(key, preference);
    } catch {
      // Appearance still works for this page when browser storage is unavailable.
    }
  }

  // Resolve the theme before the stylesheet or page content is parsed.
  if (accountTheme) saveTheme(accountTheme);
  else applyTheme(readPreference());

  system.addEventListener("change", () => applyTheme(preference));
  window.addEventListener("storage", event => {
    if (!accountTheme && (event.key === key || event.key === null)) applyTheme(readPreference());
  });

  document.addEventListener("DOMContentLoaded", () => {
    const toggle = document.querySelector("#theme-toggle");
    const form = document.querySelector("#theme-form");
    const status = document.querySelector("#theme-message");
    if (!toggle) return;
    applyTheme(preference);
    toggle.hidden = false;

    toggle.addEventListener("click", async () => {
      if (toggle.getAttribute("aria-disabled") === "true") return;
      const next = root.dataset.theme === "dark" ? "light" : "dark";
      status.textContent = "";
      if (!form) {
        saveTheme(next);
        return;
      }
      toggle.setAttribute("aria-disabled", "true");
      const data = new FormData(form);
      data.set("theme", next);
      try {
        const response = await fetch(form.action, {method: "POST", body: data, redirect: "error"});
        if (!response.ok) throw new Error("Theme update failed");
        const {theme} = await response.json();
        saveTheme(theme);
        const appearance = document.querySelector("#id_theme");
        if (appearance) appearance.value = theme;
      } catch {
        status.textContent = "Couldn’t save appearance. Try again.";
      } finally {
        toggle.removeAttribute("aria-disabled");
      }
    });
  });
})();
