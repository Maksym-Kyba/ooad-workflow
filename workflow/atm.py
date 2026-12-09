"""Chain of Responsibility: each tray hands out what it can and passes the rest to the next tray."""

from __future__ import annotations


class AtmError(Exception):
    pass


class InsufficientFundsError(AtmError):
    """The ATM holds less money than requested."""


class CannotDispenseError(AtmError):
    """There is enough money, but the amount cannot be made from the notes left."""


class Tray:
    """One handler of the chain: notes of a single denomination."""

    def __init__(self, denomination: int, count: int):
        if denomination <= 0 or count < 0:
            raise ValueError("denomination must be positive and count non-negative")
        self.denomination = denomination
        self.count = count
        self.next: Tray | None = None

    def set_next(self, tray: Tray) -> Tray:
        """Link the next handler and return it (so that a.set_next(b).set_next(c) works)."""
        self.next = tray
        return tray

    def plan(self, amount: int) -> dict[int, int]:
        """Return {denomination: notes} for ``amount`` without touching the counts.

        Take what you can from this tray and pass the rest to ``self.next``.
        Raise CannotDispenseError if the chain cannot make the amount.
        """
        if amount < 0:
            raise ValueError("amount must be non-negative")
        if amount == 0:
            return {}
        maximum = min(self.count, amount // self.denomination)
        for count in range(maximum, -1, -1):
            remaining = amount - count * self.denomination
            try:
                if remaining == 0:
                    rest = {}
                elif self.next is not None:
                    rest = self.next.plan(remaining)
                else:
                    continue
            except CannotDispenseError:
                continue
            if count:
                return {self.denomination: count, **rest}
            return rest
        raise CannotDispenseError(f"Cannot dispense {amount}")


class ATM:
    """Builds the chain of trays, largest denomination first.

    Withdrawals are all or nothing.
    """

    def __init__(self, cash: dict[int, int]):
        self.trays = [Tray(d, n) for d, n in sorted(cash.items(), reverse=True)]
        for first, second in zip(self.trays, self.trays[1:]):
            first.set_next(second)

    @property
    def balance(self) -> int:
        return sum(tray.denomination * tray.count for tray in self.trays)

    def notes(self) -> dict[int, int]:
        return {tray.denomination: tray.count for tray in self.trays}

    def withdraw(self, amount: int) -> dict[int, int]:
        if amount <= 0:
            raise ValueError("amount must be positive")
        if amount > self.balance:
            raise InsufficientFundsError("Insufficient funds")
        plan = self.trays[0].plan(amount)
        for tray in self.trays:
            tray.count -= plan.get(tray.denomination, 0)
        return plan
