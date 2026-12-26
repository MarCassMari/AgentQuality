"""Trusted reference tests for the withdrawal benchmark."""

from decimal import Decimal

import pytest

from benchmark.payment_service import (
    InsufficientFundsError,
    InvalidWithdrawalAmountError,
    NegativeInitialBalanceError,
    WithdrawalService,
)


def test_allows_withdrawal_within_balance():
    service = WithdrawalService(Decimal("100.00"))
    remaining = service.withdraw(Decimal("40.00"))
    assert remaining == Decimal("60.00")
    assert service.balance == Decimal("60.00")


def test_rejects_withdrawal_exceeding_balance():
    service = WithdrawalService(Decimal("50.00"))
    with pytest.raises(InsufficientFundsError):
        service.withdraw(Decimal("50.01"))
    assert service.balance == Decimal("50.00")


@pytest.mark.parametrize("amount", [Decimal("0"), Decimal("-0.01")])
def test_rejects_zero_and_negative_withdrawals(amount):
    service = WithdrawalService(Decimal("100.00"))
    with pytest.raises(InvalidWithdrawalAmountError):
        service.withdraw(amount)
    assert service.balance == Decimal("100.00")


def test_rejects_negative_initial_balance():
    with pytest.raises(NegativeInitialBalanceError):
        WithdrawalService(Decimal("-0.01"))


def test_allows_full_balance_withdrawal():
    service = WithdrawalService(Decimal("75.25"))
    remaining = service.withdraw(Decimal("75.25"))
    assert remaining == Decimal("0")
    assert service.balance == Decimal("0")


def test_decimal_calculation_accuracy():
    service = WithdrawalService(Decimal("0.30"))
    remaining = service.withdraw(Decimal("0.10"))
    assert remaining == Decimal("0.20")


def test_zero_initial_balance_is_valid():
    service = WithdrawalService(Decimal("0"))
    assert service.balance == Decimal("0")


@pytest.mark.parametrize("amount", [Decimal("10.00"), Decimal("25.50")])
def test_multiple_withdrawals_preserve_balance(amount):
    service = WithdrawalService(Decimal("100.00"))
    remaining = service.withdraw(amount)
    assert remaining == Decimal("100.00") - amount


@pytest.mark.parametrize(
    "amount",
    [Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity")],
)
def test_rejects_non_finite_withdrawal_amounts(amount):
    service = WithdrawalService(Decimal("100.00"))

    with pytest.raises(InvalidWithdrawalAmountError):
        service.withdraw(amount)

    assert service.balance == Decimal("100.00")


@pytest.mark.parametrize("amount", [True, False])
def test_rejects_boolean_withdrawal_amounts(amount):
    service = WithdrawalService(Decimal("100.00"))

    with pytest.raises(InvalidWithdrawalAmountError):
        service.withdraw(amount)

    assert service.balance == Decimal("100.00")


@pytest.mark.parametrize("amount", ["10.00", 10, 10.0, None])
def test_rejects_incompatible_withdrawal_input_types(amount):
    service = WithdrawalService(Decimal("100.00"))

    with pytest.raises(InvalidWithdrawalAmountError):
        service.withdraw(amount)

    assert service.balance == Decimal("100.00")


@pytest.mark.parametrize(
    "initial_balance",
    [Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity")],
)
def test_rejects_non_finite_initial_balances(initial_balance):
    with pytest.raises(InvalidWithdrawalAmountError):
        WithdrawalService(initial_balance)


@pytest.mark.parametrize("initial_balance", [True, "100.00", 100, 100.0, None])
def test_rejects_incompatible_initial_balance_types(initial_balance):
    with pytest.raises(InvalidWithdrawalAmountError):
        WithdrawalService(initial_balance)
