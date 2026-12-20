const assert = require("node:assert/strict");
const fs = require("node:fs");
const math = require("node:vm").runInNewContext(
  fs.readFileSync("static/js/invoice.js","utf8") + "\n({lineAmount, taxAmount, format, hundredths})"
);
const {lineAmount, taxAmount, format, hundredths: parse} = math;
const subtotal = lineAmount(parse("2"),parse("1750.25")) + lineAmount(parse("1.5"),parse("400"));
assert.equal(format(subtotal), "4100.50");
assert.equal(format(subtotal + taxAmount(subtotal,parse("7.5"))), "4408.04");
assert.equal(format(lineAmount(parse(".5"),parse(".01"))), "0.01");
assert.equal(format(taxAmount(5n,1000n)), "0.01");
for (const invalid of ["", "1e2", "-1", "0.003"]) assert.throws(() => parse(invalid));
assert.throws(() => lineAmount(0n,1n));
assert.throws(() => taxAmount(1n,10001n));
console.log("Invoice preview checks passed");
