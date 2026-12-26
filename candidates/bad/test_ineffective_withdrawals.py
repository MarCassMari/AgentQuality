"""Intentionally weak candidate tests used as controlled evaluation fixtures."""

from decimal import Decimal

from benchmark.payment_service import WithdrawalService


def test_service_can_be_created():
    service = WithdrawalService(Decimal("100.00"))

    assert service is not None


def test_positive_withdrawal_returns_a_value():
    service = WithdrawalService(Decimal("100.00"))

    remaining = service.withdraw(Decimal("10.00"))

    assert remaining is not None
