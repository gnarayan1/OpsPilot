"""Local, single-process estimated cost ledger, NOT an AWS billing cap."""
from decimal import Decimal

class BudgetExceeded(Exception):
    pass

class Ledger:
    def __init__(self, limit_usd: str):
        self.limit = Decimal(limit_usd)
        if not self.limit.is_finite() or self.limit <= 0:
            raise ValueError("limit must be positive and finite")
        self.reserved = Decimal("0")
        self.spent = Decimal("0")

    @staticmethod
    def _amount(value: str) -> Decimal:
        amount = Decimal(value)
        if not amount.is_finite() or amount < 0:
            raise ValueError("amount must be nonnegative and finite")
        return amount

    def reserve(self, estimate_usd: str):
        amount = self._amount(estimate_usd)
        if self.spent + self.reserved + amount > self.limit:
            raise BudgetExceeded("estimated budget exhausted")
        self.reserved += amount
        return amount

    def reconcile(self, reserved: Decimal, actual_usd: str):
        actual = self._amount(actual_usd)
        if reserved < 0 or reserved > self.reserved:
            raise ValueError("invalid reservation")
        self.reserved -= reserved
        self.spent += actual
        # Actual expense can exceed estimate. Record it and fail closed.
        if self.spent + self.reserved > self.limit:
            raise BudgetExceeded("actual usage exceeded estimated budget")
