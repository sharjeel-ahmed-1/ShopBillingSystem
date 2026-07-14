from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Iterable, Protocol


class BillRepository(Protocol):
    def save_bill(self, bill: dict[str, Any]) -> str:
        ...


@dataclass(frozen=True)
class Item:
    name: str
    quantity: Decimal
    unit_price: Decimal


class BillingService:
    def __init__(self, repository: BillRepository) -> None:
        self._repository = repository

    @staticmethod
    def _to_decimal(value: Any) -> Decimal:
        return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def create_bill(self, customer_name: str, items: Iterable[dict[str, Any]]) -> tuple[str, dict[str, Any]]:
        normalized_items = []

        for raw_item in items:
            name = str(raw_item["name"]).strip()
            if not name:
                raise ValueError("Item name is required")

            quantity = self._to_decimal(raw_item["quantity"])
            unit_price = self._to_decimal(raw_item["unit_price"])

            if quantity <= Decimal("0"):
                raise ValueError("Item quantity must be greater than zero")
            if unit_price < Decimal("0"):
                raise ValueError("Item unit price cannot be negative")

            line_total = (quantity * unit_price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            normalized_items.append(
                {
                    "name": name,
                    "quantity": float(quantity),
                    "unit_price": float(unit_price),
                    "line_total": float(line_total),
                }
            )

        if not normalized_items:
            raise ValueError("At least one item is required")

        total_amount = sum(Decimal(str(item["line_total"])) for item in normalized_items)
        bill = {
            "customer_name": customer_name.strip(),
            "items": normalized_items,
            "total_amount": float(total_amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
            "created_at": datetime.now(timezone.utc),
        }

        bill_id = self._repository.save_bill(bill)
        return bill_id, bill
