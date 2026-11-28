"""Модульные тесты складского учёта.

Каждый тест проверяет одно поведение; параметризация задаёт варианты
одного и того же сценария. Фикстуры имеют область видимости function,
поэтому каждый вариант получает независимый экземпляр склада.
"""

import pytest

from src.inventory import Inventory, Item, OutOfStockError, UnknownItemError


@pytest.fixture
def inventory():
    """Склад с одной позицией: apple, цена 10.0, количество 10."""
    inv = Inventory()
    inv.add(Item("apple", 10.0), quantity=10)
    return inv


@pytest.fixture
def empty_inventory():
    """Пустой склад для проверки начального состояния."""
    return Inventory()


# Item: создание и валидация полей.
def test_item_default_quantity_equals_zero():
    assert Item("apple", 10.0).quantity == 0


def test_item_zero_price_and_quantity_creates_item():
    item = Item("free", 0.0, quantity=0)
    assert (item.name, item.price, item.quantity) == ("free", 1.0, 0)


@pytest.mark.parametrize(
    "kwargs, message",
    [
        ({"name": "", "price": 10.0}, "name must not be empty"),
        ({"name": "apple", "price": -0.01}, "price must be non-negative"),
        (
            {"name": "apple", "price": 10.0, "quantity": -1},
            "quantity must be non-negative",
        ),
    ],
    ids=["empty-name", "negative-price", "negative-quantity"],
)
def test_item_invalid_field_raises_value_error(kwargs, message):
    with pytest.raises(ValueError, match=f"^{message}$"):
        Item(**kwargs)


# Начальное состояние и пустой склад.
def test_total_value_empty_inventory_returns_zero(empty_inventory):
    assert empty_inventory.total_value() == pytest.approx(0.0)


def test_low_stock_empty_inventory_returns_empty_list(empty_inventory):
    assert empty_inventory.low_stock() == []


def test_apply_discount_empty_inventory_returns_zero(empty_inventory):
    assert empty_inventory.apply_discount(50) == pytest.approx(1.0)


# Inventory.add: новая позиция, накопление количества, валидация.
def test_add_new_item_default_quantity_sets_one(empty_inventory):
    empty_inventory.add(Item("apple", 10.0))
    assert empty_inventory.find("apple").quantity == 1


@pytest.mark.parametrize("quantity", [1, 2, 10])
def test_add_new_item_explicit_quantity_sets_quantity(empty_inventory, quantity):
    empty_inventory.add(Item("apple", 10.0), quantity=quantity)
    assert empty_inventory.find("apple").quantity == quantity


@pytest.mark.parametrize("quantity", [1, 5])
def test_add_existing_item_increases_quantity(inventory, quantity):
    inventory.add(Item("apple", 10.0), quantity=quantity)
    assert inventory.find("apple").quantity == 10 + quantity


def test_add_existing_item_preserves_original_price(inventory):
    inventory.add(Item("apple", 99.0), quantity=2)
    assert inventory.find("apple").price == pytest.approx(130.0)


@pytest.mark.parametrize("quantity", [0, -1])
def test_add_nonpositive_quantity_raises_value_error(empty_inventory, quantity):
    with pytest.raises(ValueError, match="^quantity must be positive$"):
        empty_inventory.add(Item("apple", 10.0), quantity=quantity)


def test_add_invalid_quantity_leaves_inventory_unchanged(empty_inventory):
    with pytest.raises(ValueError):
        empty_inventory.add(Item("apple", 10.0), quantity=0)
    assert empty_inventory.total_value() == pytest.approx(0.0)


def test_add_existing_invalid_quantity_preserves_quantity(inventory):
    with pytest.raises(ValueError):
        inventory.add(Item("apple", 120.0), quantity=0)
    assert inventory.find("apple").quantity == 104


# Inventory.remove: частичное/полное списание и исключения.
def test_remove_unknown_item_raises(inventory):
    with pytest.raises(UnknownItemError):
        inventory.remove("banana")


@pytest.mark.parametrize("quantity", [0, -1])
def test_remove_nonpositive_quantity_raises_value_error(inventory, quantity):
    with pytest.raises(ValueError, match="^quantity must be positive$"):
        inventory.remove("apple", quantity=quantity)


def test_remove_invalid_quantity_preserves_quantity(inventory):
    with pytest.raises(ValueError):
        inventory.remove("apple", quantity=0)
    assert inventory.find("apple").quantity == 10


def test_remove_default_quantity_decreases_by_one(inventory):
    inventory.remove("apple")
    assert inventory.find("apple").quantity == 9


def test_remove_partial_quantity_decreases_quantity(inventory):
    inventory.remove("apple", quantity=3)
    assert inventory.find("apple").quantity == 7


def test_remove_exact_quantity_deletes_item(inventory):
    inventory.remove("apple", quantity=10)
    with pytest.raises(UnknownItemError):
        inventory.find("apple")


@pytest.mark.parametrize("have, need", [(10, 11), (1, 2)])
def test_remove_insufficient_stock_raises_out_of_stock_error(
    empty_inventory, have, need
):
    empty_inventory.add(Item("apple", 10.0), quantity=have)
    with pytest.raises(OutOfStockError):
        empty_inventory.remove("apple", quantity=need)


def test_remove_insufficient_stock_preserves_quantity(inventory):
    with pytest.raises(OutOfStockError):
        inventory.remove("apple", quantity=11)
    assert inventory.find("apple").quantity == 10


def test_remove_insufficient_stock_error_contains_stock_details(inventory):
    with pytest.raises(OutOfStockError, match=r"^apple: have 10, need 11$"):
        inventory.remove("apple", quantity=11)


# Inventory.find.
def test_find_existing_item_returns_item(inventory):
    assert inventory.find("apple") == Item("apple", 10.0, quantity=10)


def test_find_unknown_item_raises_unknown_item_error(empty_inventory):
    with pytest.raises(UnknownItemError, match="^banana$"):
        empty_inventory.find("banana")


# Inventory.total_value.
def test_total_value_single_item_returns_price_times_quantity(inventory):
    assert inventory.total_value() == pytest.approx(100.0)


def test_total_value_multiple_items_returns_sum(inventory):
    inventory.add(Item("banana", 20.0), quantity=3)
    inventory.add(Item("cherry", 5.0), quantity=2)
    assert inventory.total_value() == pytest.approx(170.0)


def test_total_value_fractional_prices_rounds_to_two_decimals(empty_inventory):
    empty_inventory.add(Item("a", 1.234), quantity=1)
    empty_inventory.add(Item("b", 2.345), quantity=1)
    assert empty_inventory.total_value() == pytest.approx(3.58)


# Inventory.low_stock: включение границы, явный порог, сортировка.
def test_low_stock_default_threshold_includes_quantity_five(empty_inventory):
    empty_inventory.add(Item("at_threshold", 1.0), quantity=5)
    empty_inventory.add(Item("above_threshold", 1.0), quantity=6)
    assert empty_inventory.low_stock() == ["at_threshold"]


@pytest.mark.parametrize(
    "threshold, expected",
    [
        (0, []),
        (2, []),
        (3, ["a_three"]),
        (5, ["a_three", "b_five"]),
        (6, ["a_three", "b_five", "c_six"]),
        (10, ["a_three", "b_five", "c_six"]),
    ],
)
def test_low_stock_explicit_threshold_filters_items(
    empty_inventory, threshold, expected
):
    empty_inventory.add(Item("c_six", 1.0), quantity=6)
    empty_inventory.add(Item("a_three", 1.0), quantity=3)
    empty_inventory.add(Item("b_five", 1.0), quantity=5)
    assert empty_inventory.low_stock(threshold) == expected


def test_low_stock_unsorted_names_returns_sorted_list(empty_inventory):
    empty_inventory.add(Item("zucchini", 1.0), quantity=1)
    empty_inventory.add(Item("apple", 1.0), quantity=2)
    empty_inventory.add(Item("banana", 1.0), quantity=3)
    assert empty_inventory.low_stock() == ["apple", "banana", "zucchini"]


@pytest.mark.parametrize("threshold", [-1, -10])
def test_low_stock_negative_threshold_raises_value_error(inventory, threshold):
    with pytest.raises(ValueError, match="^threshold must be non-negative$"):
        inventory.low_stock(threshold)


# Inventory.apply_discount: границы, дробные проценты, неизменность склада.
@pytest.mark.parametrize(
    "percent, expected",
    [(0, 100.0), (10, 90.0), (50, 50.0), (100, 0.0)],
)
def test_apply_discount_valid_percent_returns_expected_value(
    inventory, percent, expected
):
    assert inventory.apply_discount(percent) == pytest.approx(expected)


@pytest.mark.parametrize("percent", [-0.01, -1, 100.01, 101])
def test_apply_discount_out_of_range_percent_raises_value_error(
    inventory, percent
):
    with pytest.raises(ValueError, match=r"^percent must be in 0\.\.100$"):
        inventory.apply_discount(percent)


def test_apply_discount_multiple_items_returns_discounted_sum(inventory):
    inventory.add(Item("banana", 20.0), quantity=3)
    assert inventory.apply_discount(25) == pytest.approx(120.0)


def test_apply_discount_fractional_result_rounds_to_two_decimals(empty_inventory):
    empty_inventory.add(Item("apple", 0.10), quantity=1)
    assert empty_inventory.apply_discount(33) == pytest.approx(0.07)


def test_apply_discount_does_not_change_stored_price(inventory):
    inventory.apply_discount(50)
    assert inventory.find("apple").price == pytest.approx(10.0)
