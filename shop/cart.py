"""Корзина покупателя."""

from shop.item import Item
from shop.service import TintingService


class Cart:
    """Корзина покупателя: позиции и их количество."""

    def __init__(self, customer):
        self.customer = customer
        self.items = []

    def add(self, item, quantity=1):
        """Добавить позицию в корзину. Колеровка требует базовую краску в корзине."""
        if not isinstance(item, Item):
            raise TypeError("only Item can be added to cart")
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            raise ValueError("quantity must be a whole number greater than 0")
        if isinstance(item, TintingService):
            self._check_tinting(item, quantity)
        self.items.append((item, quantity))

    def _check_tinting(self, service, quantity):
        base_qty = sum(q for i, q in self.items if i is service.base)
        if base_qty == 0:
            raise ValueError("base paint must be in cart before tinting")
        tinted_qty = sum(
            q for i, q in self.items if isinstance(i, TintingService) and i.base is service.base
        )
        if tinted_qty + quantity > base_qty:
            raise ValueError("tinting quantity exceeds base paint quantity")

    def total(self):
        """Сумма без доставки."""
        return sum(item.price * qty for item, qty in self.items)

    def shipping_total(self):
        """Доставка всех позиций, по каждой штуке."""
        return sum(item.shipping_cost() * qty for item, qty in self.items)

    def __len__(self):
        return sum(qty for _, qty in self.items)

    def __str__(self):
        lines = [f"Корзина {self.customer.name}: {len(self)} шт."]
        lines += [f"  {item.name} x{qty}" for item, qty in self.items]
        return "\n".join(lines)
