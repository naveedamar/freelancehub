const board = document.querySelector(".board");
if (board) {
  let card;
  const feedback = document.querySelector("#board-status");
  board.addEventListener("dragstart", event => {
    card = event.target.closest(".card");
    if (card) event.dataTransfer.setData("text/plain", card.dataset.id);
  });
  board.addEventListener("dragend", () => { card = null; });
  board.addEventListener("dragover", event => {
    if (card && event.target.closest(".lane")) event.preventDefault();
  });
  board.addEventListener("drop", async event => {
    const lane = event.target.closest(".lane");
    const before = event.target.closest(".card");
    if (!card || !lane || card === before || board.ariaBusy === "true") return;
    event.preventDefault();
    const form = card.querySelector(".move");
    const data = new FormData(form);
    data.set("status", lane.dataset.column);
    if (before) data.set("before", before.dataset.id);
    feedback.textContent = "Saving order…";
    board.ariaBusy = "true";
    try {
      const response = await fetch(form.action, {method:"POST", body:data, headers:{Accept:"application/json"}});
      if (!response.ok || !(await response.json()).saved) throw Error();
      location.reload();
    } catch {
      board.ariaBusy = "false";
      feedback.textContent = "Move not confirmed. Refresh to check the order and try again.";
    }
  });
}
