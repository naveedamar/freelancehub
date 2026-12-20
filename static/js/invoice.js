// Inputs are hundredths. Integer arithmetic keeps the preview aligned with Decimal.
function hundredths(value) {
  if (!/^(?:\d+\.?\d{0,2}|\.\d{1,2})$/.test(value) || value.length > 24) throw Error();
  const [whole, fraction = ""] = value.split(".");
  return BigInt(whole || "0") * 100n + BigInt(fraction.padEnd(2, "0"));
}
function lineAmount(quantity, price) {
  if (quantity <= 0n) throw Error();
  return (quantity * price + 50n) / 100n;
}
function taxAmount(subtotal, rate) {
  if (rate > 10000n) throw Error();
  return (subtotal * rate + 5000n) / 10000n;
}
function format(value) {
  return String(value / 100n) + "." + String(value % 100n).padStart(2, "0");
}
function formatDate(value) {
  const parts = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);
  if (parts) return `${parts[3]}/${parts[2]}/${parts[1]}`;
  return /^\d{2}\/\d{2}\/\d{4}$/.test(value) ? value : "";
}
if (typeof document !== "undefined") {
  const form = document.querySelector("#builder");
  const count = form.elements["items-TOTAL_FORMS"];
  const summary = document.querySelector("#totals");
  function refresh() {
    const breakdown = document.querySelector("#breakdown");
    breakdown.replaceChildren();
    const fields = form.elements;
    document.querySelector("#recipient").textContent = [
      fields.client.selectedOptions[0]?.text, formatDate(fields.issue.value), formatDate(fields.due.value)
    ].filter(Boolean).join(" · ");
    let subtotal = 0n;
    let valid = true;
    for (const line of form.querySelectorAll(".line")) {
      const output = line.querySelector("output");
      output.textContent = "—";
      const input = name => line.querySelector('[name$="-' + name + '"]');
      if (input("DELETE").checked) continue;
      try {
        const amount = lineAmount(hundredths(input("quantity").value), hundredths(input("unit_price").value));
        subtotal += amount;
        output.textContent = format(amount);
        const item = document.createElement("p");
        item.textContent = input("description").value + " · " + format(amount);
        breakdown.append(item);
      } catch { valid = false; }
    }
    try {
      if (!valid) throw Error();
      const tax = taxAmount(subtotal, hundredths(fields.tax_rate.value));
      summary.textContent = "Subtotal " + format(subtotal) + " · Tax " + format(tax) +
        " · Total " + fields.currency.value + " " + format(subtotal + tax);
    } catch {
      summary.textContent = "Check quantities, prices and tax to see the total.";
    }
  }
  document.querySelector("#add-line").addEventListener("click", () => {
    if (Number(count.value) >= 50) return;
    const lines = document.querySelector("#lines");
    lines.insertAdjacentHTML("beforeend", document.querySelector("#prototype").innerHTML.replaceAll("__prefix__", count.value));
    count.value = String(Number(count.value) + 1);
    lines.lastElementChild.querySelector('input[type="text"]').focus();
    refresh();
  });
  form.addEventListener("input", refresh);
  refresh();
}
