"""Деньги: сумма с валютой."""


class Money:
    """Сумма денег в валюте."""

    def __init__(self, amount, currency="RUB"):
        self.amount = amount
        self.currency = currency

    def __str__(self):
        return f"{self.amount} {self.currency}"

    def __repr__(self):
        return f"Money(amount={self.amount!r}, currency={self.currency!r})"

    def __eq__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return self.amount == other.amount and self.currency == other.currency

    def __hash__(self):
        return hash((self.amount, self.currency))

    def __add__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError("cannot add money in different currencies")
        return Money(self.amount + other.amount, self.currency)


if __name__ == "__main__":
    print(str(Money(5)), repr(Money(5)))
    print(Money(5) == Money(5), Money(5) == Money(7), Money(5, "USD") == Money(5))
    print(Money(5) + Money(7))
    print(Money(5) == 5)
    try:
        Money(5) + Money(5, "USD")
    except ValueError as error:
        print("ValueError:", error)
