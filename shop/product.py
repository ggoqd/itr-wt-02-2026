"""Физический товар магазина красок."""

from shop.item import Item
from shop.review import Review

PRODUCT_TYPES = ("paint", "aerosol", "primer", "brush")
TINTABLE_TYPES = ("paint", "aerosol")
HAZARDOUS_TYPES = ("aerosol",)


def _check_optional_positive(value, field):
    if value is None:
        return None
    if not isinstance(value, (int, float)) or isinstance(value, bool) or value <= 0:
        raise ValueError(f"{field} must be a number greater than 0")
    return value


class Product(Item):
    """Физический товар: тип, цена за штуку и необязательные вес, объём и колеровка."""

    def __init__(self, name, product_type, price, weight_kg=None, volume_l=None, tint=None):
        super().__init__(name, price)
        self.product_type = product_type
        self.weight_kg = weight_kg
        self.volume_l = volume_l
        self.tint = tint
        self.reviews = []

    @property
    def product_type(self):
        return self._product_type

    @product_type.setter
    def product_type(self, value):
        if value not in PRODUCT_TYPES:
            raise ValueError("unknown product type")
        self._product_type = value

    @property
    def weight_kg(self):
        return self._weight_kg

    @weight_kg.setter
    def weight_kg(self, value):
        self._weight_kg = _check_optional_positive(value, "weight")

    @property
    def volume_l(self):
        return self._volume_l

    @volume_l.setter
    def volume_l(self, value):
        self._volume_l = _check_optional_positive(value, "volume")

    @property
    def tint(self):
        return self._tint

    @tint.setter
    def tint(self, value):
        if value is not None and self._product_type not in TINTABLE_TYPES:
            raise ValueError("only paint and aerosol can be tinted")
        self._tint = value

    @property
    def hazardous(self):
        return self._product_type in HAZARDOUS_TYPES

    def title(self):
        """Название с колеровкой, если она есть."""
        if self._tint is None:
            return self.name
        return f"{self.name} ({self._tint})"

    def shipping_cost(self):
        """Доставка: база, плюс 50 руб. за кг, плюс надбавка за опасный груз."""
        cost = 150 + 50 * (self._weight_kg or 0)
        if self.hazardous:
            cost += 200
        return round(cost)

    def add_review(self, customer, rating, text=""):
        """Создать отзыв и привязать его к товару."""
        review = Review(customer, self, rating, text)
        self.reviews.append(review)
        return review

    def remove_review(self, review):
        """Удалить отзыв из товара."""
        self.reviews.remove(review)

    def average_rating(self):
        """Средняя оценка или None, если отзывов нет."""
        if not self.reviews:
            return None
        return sum(r.rating for r in self.reviews) / len(self.reviews)
