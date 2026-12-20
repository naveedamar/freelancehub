document.body.classList.add("js");
const menu = document.querySelector("#menu");
if (menu) {
  const narrow = matchMedia("(max-width:960px)");
  function navigation(open) {
    document.body.classList.toggle("expanded", narrow.matches && open);
    document.body.classList.toggle("collapsed", !narrow.matches && !open);
    menu.setAttribute("aria-expanded", String(open));
  }
  navigation(!narrow.matches);
  narrow.addEventListener("change", () => navigation(!narrow.matches));
  menu.addEventListener("click", () => navigation(menu.getAttribute("aria-expanded") !== "true"));
  document.addEventListener("keydown", event => {
    if (event.key !== "Escape") return;
    const bell = document.querySelector(".bell");
    if (bell.open) {
      bell.open = false;
      bell.querySelector("summary").focus();
    } else if (narrow.matches && !document.querySelector("dialog[open]")) {
      navigation(false);
      menu.focus();
    }
  });
}
for (const input of document.querySelectorAll('input[type="password"]')) {
  const toggle = document.createElement("button");
  toggle.type = "button";
  toggle.className = "secondary";
  toggle.textContent = "Show password";
  toggle.setAttribute("aria-controls", input.id);
  toggle.addEventListener("click", () => {
    input.type = input.type === "password" ? "text" : "password";
    toggle.textContent = input.type === "password" ? "Show password" : "Hide password";
  });
  input.after(toggle);
}
const dialog = document.querySelector("#confirm");
document.addEventListener("submit", event => {
  const form = event.target;
  if (form.getAttribute("method")?.toLowerCase() !== "post") return;
  if (form.dataset.confirm && !form.dataset.accepted) {
    event.preventDefault();
    const submitter = event.submitter;
    document.querySelector("#warning").textContent = form.dataset.confirm;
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
    event.submitter.dataset.label = event.submitter.textContent;
    event.submitter.textContent = "Working…";
  }
});
window.addEventListener("pageshow", () => {
  document.querySelectorAll('form[aria-busy]').forEach(form => form.removeAttribute("aria-busy"));
  document.querySelectorAll("button[data-label]").forEach(button => { button.textContent = button.dataset.label; });
});
document.querySelector("#print")?.addEventListener("click", () => window.print());
const transcript = document.querySelector(".transcript");
if (transcript) transcript.scrollTop = transcript.scrollHeight;
