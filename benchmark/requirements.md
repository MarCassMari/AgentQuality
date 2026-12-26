# Financial Withdrawal Benchmark Requirements

## BR-001 — Allow Valid Withdrawals

A withdrawal is allowed when its amount is greater than zero and does not exceed the currently available balance.

## BR-002 — Reject Insufficient Funds

A withdrawal must be rejected with `InsufficientFundsError` when the requested amount exceeds the available balance.

## BR-003 — Reject Invalid Amounts

Zero and negative withdrawal amounts must be rejected with `InvalidWithdrawalAmountError`.

## BR-004 — Calculate Remaining Balance Accurately

The remaining balance must be calculated with `Decimal` arithmetic and returned accurately. Fractional decimal values must not be affected by binary floating-point rounding.

## BR-005 — Reject Negative Initial Balances

Creating a withdrawal service with a negative initial balance must raise `NegativeInitialBalanceError`. Zero is a valid initial balance.
