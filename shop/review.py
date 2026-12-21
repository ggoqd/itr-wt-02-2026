"""Отзыв покупателя на товар."""


class Review:
    """Отзыв покупателя; оценка от 1 до 5."""

    def __init__(self, customer, product, rating, text=""):
        self.customer = customer
        self.product = product
        self.rating = rating
        self.text = text

    @property
    def rating(self):
        return self._rating

    @rating.setter
    def rating(self, value):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not 1 <= value <= 5:
            raise ValueError("rating must be a number from 1 to 5")
        self._rating = value

    def is_positive(self):
        """Положительный ли отзыв: оценка 4 и выше."""
        return self._rating >= 4
