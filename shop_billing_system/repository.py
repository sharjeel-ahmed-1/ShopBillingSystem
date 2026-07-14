from __future__ import annotations

from typing import Any


class MongoBillRepository:
    def __init__(
        self,
        uri: str = "mongodb://localhost:27017/",
        db_name: str = "shop_billing",
        collection_name: str = "bills",
        collection: Any | None = None,
    ) -> None:
        if collection is not None:
            self._collection = collection
            return

        try:
            from pymongo import MongoClient
        except ModuleNotFoundError as exc:
            raise RuntimeError("pymongo is required to use MongoBillRepository") from exc

        client = MongoClient(uri)
        self._collection = client[db_name][collection_name]

    def save_bill(self, bill: dict[str, Any]) -> str:
        result = self._collection.insert_one(bill)
        return str(result.inserted_id)

    def list_bills(self) -> list[dict[str, Any]]:
        bills = []
        for bill in self._collection.find().sort("created_at", -1):
            copied = dict(bill)
            if "_id" in copied:
                copied["_id"] = str(copied["_id"])
            bills.append(copied)
        return bills
