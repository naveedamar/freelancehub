from datetime import date, timedelta
from decimal import Decimal as D
from unittest import TestCase

from billing.money import status, totals


class MoneyTests(TestCase):
    def test_round_each_line(self):
        lines = [(D("0.5"), D("0.01"))] * 2
        self.assertEqual(totals(lines, D(0)), (D(".02"), D(0), D(".02")))

    def test_round_tax_up(self):
        self.assertEqual(totals([(D(1), D(".05"))], D(10)), (D(".05"), D(".01"), D(".06")))

    def test_multi_item(self):
        lines = [(D(2), D("1750.25")), (D("1.5"), D(400))]
        self.assertEqual(totals(lines, D("7.5")), (D("4100.50"), D("307.54"), D("4408.04")))

    def test_invalid(self):
        for qty, price, tax in [(0, 1, 0), (-1, 1, 0), (1, -1, 0), (1, 1, -1), (1, 1, 101)]:
            with self.assertRaises(ValueError):
                totals([(D(qty), D(price))], D(tax))

    def test_status(self):
        today = date.today()
        yesterday = today - timedelta(days=1)
        self.assertEqual(status(D(1), today, today), "Pending")
        self.assertEqual(status(D(1), yesterday, today), "Overdue")
        self.assertEqual(status(D(0), yesterday, today), "Paid")
