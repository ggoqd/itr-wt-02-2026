"""Услуги магазина красок."""

from shop.item import Item
from shop.product import Product
from shop.tint import Tint


class TintingService(Item):
    """Колеровка краски-базы кодом цвета; стоимость работы, без доставки."""

    def __init__(self, base, tint, price=150):
        if not isinstance(base, Product) or base.product_type != "paint":
            raise ValueError("tinting is only possible for paint")
        if base.tint is not None:
            raise ValueError("base paint is already tinted")
        if not isinstance(tint, Tint):
            raise TypeError("tint must be a Tint")
        super().__init__(f"Колеровка {tint}", price)
        self.base = base
        self.tint = tint

    def tinted_product(self):
        """Новый товар той же краски с применённым цветом; база не меняется."""
        return Product(
            self.base.name,
            "paint",
            self.base.price,
            weight_kg=self.base.weight_kg,
            volume_l=self.base.volume_l,
            tint=self.tint,
        )

    def shipping_cost(self):
        """Услуга не доставляется."""
        return 0
