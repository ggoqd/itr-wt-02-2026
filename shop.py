"""Магазин красок: единая модель товара, колеровка, отзывы и корзина."""

PRODUCT_TYPES = ("paint", "aerosol", "primer", "brush")
TINTABLE_TYPES = ("paint", "aerosol")
HAZARDOUS_TYPES = ("aerosol",)


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _check_positive(value, field):
    if not _is_number(value) or value <= 0:
        raise ValueError(f"{field} must be a number greater than 0")
    return value


def _check_optional_positive(value, field):
    if value is None:
        return None
    return _check_positive(value, field)


def _check_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must not be empty")
    return value.strip()


class Tint:
    """Код колеровки: система (RAL, NCS или custom) и код цвета."""

    systems = ("RAL", "NCS", "custom")

    def __init__(self, system, code):
        self.system = system
        self.code = code

    @property
    def system(self):
        return self._system

    @system.setter
    def system(self, value):
        if value not in self.systems:
            raise ValueError("unknown tint system")
        self._system = value

    @property
    def code(self):
        return self._code

    @code.setter
    def code(self, value):
        self._code = _check_text(value, "tint code")

    def __str__(self):
        return f"{self._system} {self._code}"


class Product:
    """Товар магазина: тип, цена за штуку и необязательные вес, объём и колеровка."""

    def __init__(self, name, product_type, price, weight_kg=None, volume_l=None, tint=None):
        self.name = name
        self.product_type = product_type
        self.price = price
        self.weight_kg = weight_kg
        self.volume_l = volume_l
        self.tint = tint
        self.reviews = []

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = _check_text(value, "product name")

    @property
    def product_type(self):
        return self._product_type

    @product_type.setter
    def product_type(self, value):
        if value not in PRODUCT_TYPES:
            raise ValueError("unknown product type")
        self._product_type = value

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        self._price = _check_positive(value, "price")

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
            return self._name
        return f"{self._name} ({self._tint})"

    def shipping_cost(self):
        """Доставка одной штуки: база, плюс 50 руб. за кг, плюс надбавка за опасный груз."""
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


class Customer:
    """Покупатель магазина."""

    def __init__(self, name, email):
        self.name = name
        self.email = email

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = _check_text(value, "customer name")

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        if not isinstance(value, str) or "@" not in value:
            raise ValueError("email must contain '@'")
        self._email = value


class Admin(Customer):
    """Администратор: может удалять отзывы."""

    def delete_review(self, product, review):
        """Удалить отзыв из товара."""
        product.remove_review(review)


class Review:
    """Отзыв покупателя на товар; создаётся через Product.add_review()."""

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
        if not _is_number(value) or not 1 <= value <= 5:
            raise ValueError("rating must be a number from 1 to 5")
        self._rating = value

    def is_positive(self):
        """Положительный ли отзыв: оценка 4 и выше."""
        return self._rating >= 4


class Cart:
    """Корзина покупателя."""

    def __init__(self, customer):
        self.customer = customer
        self.items = []

    def add(self, product, quantity=1):
        """Добавить товар в корзину."""
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            raise ValueError("quantity must be a whole number greater than 0")
        self.items.append((product, quantity))

    def total(self):
        """Сумма без доставки."""
        return sum(p.price * q for p, q in self.items)

    def shipping_total(self):
        """Доставка всех позиций. Упрощение: стоимость считается на каждую штуку, а не на отправление."""
        return sum(p.shipping_cost() * q for p, q in self.items)


if __name__ == "__main__":
    wall = Product("Интерьерная краска", "paint", 1800, weight_kg=12, volume_l=10, tint=Tint("RAL", "5010"))
    spray = Product("Аэрозоль матовый", "aerosol", 450, weight_kg=0.6, volume_l=0.52, tint=Tint("NCS", "S 2005-Y"))
    brush = Product("Кисть 50 мм", "brush", 250)

    anna = Customer("Анна", "anna@example.com")
    cart = Cart(anna)
    cart.add(wall)
    cart.add(spray, 2)
    cart.add(brush)

    print("Сумма без доставки:", cart.total())
    print("Доставка:", cart.shipping_total())
    for product, _ in cart.items:
        print(product.title(), "-> доставка", product.shipping_cost(), "| объём:", product.volume_l)

    wall.add_review(anna, 5, "Ровно ложится")
    wall.add_review(anna, 3)
    print("Средняя оценка:", wall.average_rating())
