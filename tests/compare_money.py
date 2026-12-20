"""Run with python -m tests.compare_money from the project root."""
import json
import random
import subprocess
from decimal import Decimal

from billing.money import totals

rng = random.Random(321)
cases = []
expected = []
for _ in range(1000):
    rate = Decimal(rng.randrange(10001)) / 100
    lines = [(Decimal(rng.randrange(1, 100000)) / 100, Decimal(rng.randrange(10000000)) / 100)
             for _ in range(rng.randrange(1, 8))]
    cases.append([lines, rate])
    expected.append([format(value, ".2f") for value in totals(lines, rate)])

script = """
const fs = require('node:fs');
const cases = JSON.parse(fs.readFileSync(0, 'utf8'));
console.log(JSON.stringify(cases.map(([lines,rate]) => {
  const subtotal = lines.reduce((sum,[q,p])=>sum+lineAmount(hundredths(q),hundredths(p)),0n);
  const tax = taxAmount(subtotal,hundredths(rate));
  return [subtotal,tax,subtotal+tax].map(format);
})));
"""
with open("static/js/invoice.js") as source:
    result = subprocess.run(["node", "-e", source.read() + script],
                            input=json.dumps(cases, default=str), text=True, capture_output=True, check=True)
actual = json.loads(result.stdout)
if actual != expected:
    raise AssertionError("Preview and backend differ")
print(f"{len(cases)} invoice previews matched Decimal totals.")
