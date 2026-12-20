document.body.classList.add("js");
const navButton = document.querySelector("#menu, #public-toggle");
const bell = document.querySelector(".bell");

if (navButton) {
  const nav = document.getElementById(navButton.getAttribute("aria-controls"));
  const narrow = matchMedia("(max-width: 960px)");
  const isWorkspace = nav.id === "side";

  function setNavigation(open) {
    navButton.setAttribute("aria-expanded", String(open));
    document.body.classList.toggle("expanded", narrow.matches && open);
    document.body.classList.toggle("collapsed", isWorkspace && !narrow.matches && !open);
  }
  function closeMenu() {
    if (narrow.matches) setNavigation(false);
  }
  setNavigation(!narrow.matches);
  narrow.addEventListener("change", () => setNavigation(!narrow.matches));
  navButton.addEventListener("click", () => {
    setNavigation(navButton.getAttribute("aria-expanded") !== "true");
  });
  nav.addEventListener("click", event => {
    if (event.target.closest("a")) closeMenu();
  });
  document.addEventListener("click", event => {
    if (bell && !bell.contains(event.target)) bell.open = false;
    if (!navButton.contains(event.target) && !nav.contains(event.target)) closeMenu();
  });
  document.addEventListener("keydown", event => {
    if (event.key !== "Escape" || document.querySelector("dialog[open]")) return;
    if (bell?.open) {
      bell.open = false;
      bell.querySelector("summary").focus();
    } else if (document.body.classList.contains("expanded")) {
      closeMenu();
      navButton.focus();
    }
  });
  if (!isWorkspace && location.pathname === "/") {
    const sectionLinks = [...nav.querySelectorAll('a[href^="/#"]')];
    const homeLink = nav.querySelector('a[href="/"]');
    function highlightSection() {
      const current = sectionLinks.find(link => link.hash === location.hash);
      for (const link of sectionLinks) {
        if (link === current) link.setAttribute("aria-current", "location");
        else link.removeAttribute("aria-current");
      }
      if (current) homeLink.removeAttribute("aria-current");
      else homeLink.setAttribute("aria-current", "page");
    }
    highlightSection();
    window.addEventListener("hashchange", highlightSection);
  }
}

for (const toggle of document.querySelectorAll(".eye")) {
  const input = document.getElementById(toggle.getAttribute("aria-controls"));
  toggle.hidden = false;
  toggle.addEventListener("click", () => {
    const reveal = input.type === "password";
    input.type = reveal ? "text" : "password";
    toggle.setAttribute("aria-pressed", String(reveal));
  });
}
const dialog = document.querySelector("#confirm");
document.addEventListener("submit", event => {
  const form = event.target;
  if (form.getAttribute("method")?.toLowerCase() !== "post") return;
  if (form.dataset.confirm && !form.dataset.accepted) {
    event.preventDefault();
    const submitter = event.submitter;
    document.querySelector("#warning").textContent = form.dataset.confirm;
    dialog.querySelector('[value="yes"]').textContent = submitter?.textContent.trim() || "Confirm";
    dialog.querySelector('[value="yes"]').classList.toggle("danger", submitter?.classList.contains("danger"));
    dialog.returnValue = "";
    dialog.addEventListener("close", () => {
      if (dialog.returnValue !== "yes") return;
      form.dataset.accepted = "yes";
      form.requestSubmit(submitter);
      delete form.dataset.accepted;
    }, {once:true});
    dialog.showModal();
    return;
  }
  if (form.ariaBusy === "true") {
    event.preventDefault();
    return;
  }
  form.ariaBusy = "true";
  if (event.submitter) {
    event.submitter.classList.add("busy");
    event.submitter.setAttribute("aria-disabled", "true");
  }
});
window.addEventListener("pageshow", () => {
  document.querySelectorAll('form[aria-busy]').forEach(form => form.removeAttribute("aria-busy"));
  document.querySelectorAll("button.busy").forEach(button => {
    button.classList.remove("busy");
    button.removeAttribute("aria-disabled");
  });
});
document.querySelector("#print")?.addEventListener("click", () => window.print());
const transcript = document.querySelector(".transcript");
if (transcript) transcript.scrollTop = transcript.scrollHeight;
