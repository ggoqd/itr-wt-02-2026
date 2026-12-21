"""Пользователи магазина."""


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
        if not isinstance(value, str) or not value.strip():
            raise ValueError("customer name must not be empty")
        self._name = value.strip()

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        if not isinstance(value, str) or "@" not in value:
            raise ValueError("email must contain '@'")
        self._email = value

    def __str__(self):
        return f"{self._name} <{self._email}>"


class Admin(Customer):
    """Администратор: может удалять отзывы."""

    def delete_review(self, product, review):
        """Удалить отзыв из товара."""
        product.remove_review(review)
