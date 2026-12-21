"""Базовый класс позиции магазина."""

from abc import ABC, abstractmethod


class Item(ABC):
    """Абстрактная позиция магазина: товар или услуга."""

    def __init__(self, name, price):
        self.name = name
        self.price = price

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or value <= 0:
            raise ValueError("price must be a number greater than 0")
        self._price = value

    @abstractmethod
    def shipping_cost(self):
        """Стоимость доставки одной штуки."""
