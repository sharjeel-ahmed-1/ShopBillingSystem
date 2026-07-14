import unittest

from shop_billing_system.repository import MongoBillRepository


class FakeInsertResult:
    def __init__(self, inserted_id):
        self.inserted_id = inserted_id


class FakeCursor:
    def __init__(self, docs):
        self._docs = docs

    def sort(self, *_):
        return self._docs


class FakeCollection:
    def __init__(self):
        self._data = []

    def insert_one(self, bill):
        document = dict(bill)
        document["_id"] = "abc123"
        self._data.append(document)
        return FakeInsertResult("abc123")

    def find(self):
        return FakeCursor(self._data)


class MongoBillRepositoryTests(unittest.TestCase):
    def test_save_bill_returns_inserted_id(self):
        collection = FakeCollection()
        repo = MongoBillRepository(collection=collection)

        inserted_id = repo.save_bill({"customer_name": "Alice"})

        self.assertEqual("abc123", inserted_id)

    def test_list_bills_converts_object_id_to_string(self):
        collection = FakeCollection()
        repo = MongoBillRepository(collection=collection)
        repo.save_bill({"customer_name": "Alice"})

        bills = repo.list_bills()

        self.assertEqual("abc123", bills[0]["_id"])


if __name__ == "__main__":
    unittest.main()
