from __future__ import annotations

import argparse
from typing import Any

from .billing import BillingService
from .repository import MongoBillRepository


def _parse_item(raw_item: str) -> dict[str, Any]:
    try:
        name, quantity, unit_price = raw_item.split(":", 2)
        return {"name": name, "quantity": quantity, "unit_price": unit_price}
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "Invalid item format. Use NAME:QUANTITY:UNIT_PRICE"
        ) from exc


def main() -> int:
    parser = argparse.ArgumentParser(description="Simple shop billing system using MongoDB")
    parser.add_argument("--customer", required=True, help="Customer name")
    parser.add_argument(
        "--item",
        action="append",
        required=True,
        type=_parse_item,
        help="Item in format NAME:QUANTITY:UNIT_PRICE. Repeat for multiple items.",
    )
    parser.add_argument("--mongo-uri", default="mongodb://localhost:27017/")
    parser.add_argument("--db-name", default="shop_billing")
    parser.add_argument("--collection", default="bills")
    args = parser.parse_args()

    repository = MongoBillRepository(uri=args.mongo_uri, db_name=args.db_name, collection_name=args.collection)
    service = BillingService(repository)
    bill_id, bill = service.create_bill(args.customer, args.item)

    print(f"Bill ID: {bill_id}")
    print(f"Customer: {bill['customer_name']}")
    print("Items:")
    for item in bill["items"]:
        print(
            f"- {item['name']}: {item['quantity']} x {item['unit_price']} = {item['line_total']}"
        )
    print(f"Total: {bill['total_amount']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
