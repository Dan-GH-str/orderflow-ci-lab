"""Stock limits apply to an entire order, independently for each product."""
import pytest

from orderflow import orders
from orderflow.models import Product


@pytest.fixture(autouse=True)
def catalog(monkeypatch):
    # Fixed prices and stocks keep the boundary cases independent of catalogue edits.
    monkeypatch.setattr(orders, "PRODUCTS", [
        Product(4, "Pen", 110, 90, "office"),
        Product(3, "Notebook", 320, 40, "office"),
    ])


def pens(count):
    return {"product_id": 4, "quantity": count}


def test_exact_stock_is_allowed():
    assert orders.calculate_total([pens(90)]) == 90 * 110 + 150


def test_single_line_over_stock_is_rejected():
    with pytest.raises(ValueError, match="Incorrect quantity"):
        orders.calculate_total([pens(91)])


def test_split_at_limit_matches_single_line():
    assert orders.calculate_total([pens(45), pens(45)]) == orders.calculate_total([pens(90)])


def test_split_over_stock_is_rejected():
    with pytest.raises(ValueError, match="Incorrect quantity"):
        orders.calculate_total([pens(45), pens(46)])


def test_non_adjacent_lines_share_the_limit():
    notebook = {"product_id": 3, "quantity": 1}
    with pytest.raises(ValueError, match="Incorrect quantity"):
        orders.calculate_total([pens(45), notebook, pens(46)])


def test_products_have_independent_limits():
    notebook = {"product_id": 3, "quantity": 1}
    assert orders.calculate_total([pens(90), notebook]) == 90 * 110 + 320 + 150
