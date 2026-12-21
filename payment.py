"""Способы оплаты: абстрактный базовый класс и реализации."""

from abc import ABC, abstractmethod


class PaymentMethod(ABC):
    """Способ оплаты заказа."""

    def __init__(self, title):
        self.title = title

    def describe(self):
        """Напечатать название способа оплаты."""
        print(f"Способ оплаты: {self.title}")

    @abstractmethod
    def pay(self, amount):
        """Провести оплату суммы amount."""


class CardPayment(PaymentMethod):
    """Оплата банковской картой."""

    def __init__(self, card_last_four):
        super().__init__("банковская карта")
        self.card_last_four = card_last_four

    def pay(self, amount):
        return f"Списано {amount} с карты *{self.card_last_four}"


class CashPayment(PaymentMethod):
    """Оплата наличными при получении."""

    def __init__(self):
        super().__init__("наличные")

    def pay(self, amount):
        return f"Принято {amount} наличными"


if __name__ == "__main__":
    methods = [CardPayment("1234"), CashPayment()]
    for method in methods:
        method.describe()
        print(method.pay(100))
    try:
        PaymentMethod("без реализации")
    except TypeError as error:
        print("TypeError:", error)
