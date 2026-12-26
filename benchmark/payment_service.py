"""Fictional financial withdrawal benchmark implementation."""

from decimal import Decimal


class WithdrawalError(Exception):
    """Base exception for withdrawal domain failures."""


class NegativeInitialBalanceError(WithdrawalError):
    """Raised when a withdrawal service starts with a negative balance."""


class InvalidWithdrawalAmountError(WithdrawalError):
    """Raised when a withdrawal amount is zero or negative."""


class InsufficientFundsError(WithdrawalError):
    """Raised when a withdrawal amount exceeds the available balance."""


class WithdrawalService:
    """Manage a simple balance and deterministic Decimal withdrawals."""

    def __init__(self, initial_balance: Decimal) -> None:
        self._initial_balance = self._to_decimal(initial_balance, "initial balance")
        if self._initial_balance < Decimal("0"):
            raise NegativeInitialBalanceError("Initial balance cannot be negative")
        self.balance = self._initial_balance

    def withdraw(self, amount: Decimal) -> Decimal:
        """Withdraw an amount and return the remaining balance."""
        withdrawal_amount = self._to_decimal(amount, "withdrawal amount")

        if withdrawal_amount <= Decimal("0"):
            raise InvalidWithdrawalAmountError("Withdrawal amount must be greater than zero")
        if withdrawal_amount > self.balance:
            raise InsufficientFundsError(
                f"Withdrawal amount {withdrawal_amount} exceeds balance {self.balance}"
            )

        self.balance -= withdrawal_amount
        return self.balance

    @staticmethod
    def _to_decimal(value: object, field_name: str) -> Decimal:
        if isinstance(value, bool):
            raise InvalidWithdrawalAmountError(f"{field_name} must be a Decimal")
        if not isinstance(value, Decimal):
            raise InvalidWithdrawalAmountError(f"{field_name} must be a Decimal")
        if not value.is_finite():
            raise InvalidWithdrawalAmountError(f"{field_name} must be finite")
        return value
