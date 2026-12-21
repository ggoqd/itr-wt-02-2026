"""Точка запуска магазина красок."""

from shop.cart import Cart
from shop.item import Item
from shop.product import Product
from shop.service import TintingService
from shop.tint import Tint as ColorCode
from shop.user import Admin as Manager
from shop.user import Customer


def main():
    anna = Customer("Анна", "anna@example.com")
    manager = Manager("Олег", "manager@example.com")

    base_paint = Product("Интерьерная краска", "paint", 1800, weight_kg=12, volume_l=10)
    spray = Product("Аэрозоль матовый", "aerosol", 450, weight_kg=0.6, volume_l=0.52)
    brush = Product("Кисть 50 мм", "brush", 250)
    tinting = TintingService(base_paint, ColorCode("RAL", "5010"), price=150)

    cart = Cart(anna)
    cart.add(base_paint, 2)
    cart.add(tinting, 2)
    cart.add(spray, 2)
    cart.add(brush)

    print(cart)
    print("Сумма без доставки:", cart.total())
    print("Доставка:", cart.shipping_total())
    print("Получится краска:", tinting.tinted_product().title())

    try:
        cart.add(TintingService(base_paint, ColorCode("NCS", "S 2005-Y")))
    except ValueError as error:
        print("ValueError:", error)

    try:
        TintingService(spray, ColorCode("RAL", "5010"))
    except ValueError as error:
        print("ValueError:", error)

    base_paint.add_review(anna, 5, "Ровно ложится")
    review = base_paint.add_review(anna, 2)
    manager.delete_review(base_paint, review)
    print("Отзывов после удаления:", len(base_paint.reviews))

    try:
        Item("Абстрактная позиция", 10)
    except TypeError as error:
        print("TypeError:", error)


if __name__ == "__main__":
    main()
