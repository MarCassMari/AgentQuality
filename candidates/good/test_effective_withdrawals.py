"""Effective, meaningful candidate tests for the withdrawal benchmark."""

from decimal import Decimal

import pytest

from benchmark.payment_service import (
    InsufficientFundsError,
    InvalidWithdrawalAmountError,
    NegativeInitialBalanceError,
    WithdrawalService,
)


def test_withdrawal_updates_balance_with_decimal_result():
    service = WithdrawalService(Decimal("100.00"))

    result = service.withdraw(Decimal("37.25"))

    assert result == Decimal("62.75")


def test_insufficient_funds_raises_and_does_not_change_balance():
    service = WithdrawalService(Decimal("20.00"))

    with pytest.raises(InsufficientFundsError):
        service.withdraw(Decimal("20.01"))

    assert service.balance == Decimal("20.00")


@pytest.mark.parametrize("amount", [Decimal("0"), Decimal("-1.00")])
def test_non_positive_amount_is_rejected(amount):
    service = WithdrawalService(Decimal("50.00"))

    with pytest.raises(InvalidWithdrawalAmountError):
        service.withdraw(amount)


def test_negative_initial_balance_is_rejected():
    with pytest.raises(NegativeInitialBalanceError):
        WithdrawalService(Decimal("-0.01"))


def test_full_balance_withdrawal_reaches_zero():
    service = WithdrawalService(Decimal("42.10"))

    assert service.withdraw(Decimal("42.10")) == Decimal("0")


def test_fractional_decimal_accuracy():
    service = WithdrawalService(Decimal("1.00"))

    assert service.withdraw(Decimal("0.33")) == Decimal("0.67")
