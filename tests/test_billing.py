import unittest

from shop_billing_system.billing import BillingService


class FakeRepository:
    def __init__(self) -> None:
        self.saved = []

    def save_bill(self, bill):
        self.saved.append(bill)
        return "bill-1"


class BillingServiceTests(unittest.TestCase):
    def test_create_bill_calculates_total_and_persists(self):
        repo = FakeRepository()
        service = BillingService(repo)

        bill_id, bill = service.create_bill(
            "Alice",
            [
                {"name": "Apple", "quantity": 2, "unit_price": 10},
                {"name": "Bread", "quantity": 1, "unit_price": 15.5},
            ],
        )

        self.assertEqual("bill-1", bill_id)
        self.assertEqual(35.5, bill["total_amount"])
        self.assertEqual(1, len(repo.saved))

    def test_create_bill_requires_items(self):
        service = BillingService(FakeRepository())

        with self.assertRaises(ValueError):
            service.create_bill("Bob", [])


if __name__ == "__main__":
    unittest.main()
