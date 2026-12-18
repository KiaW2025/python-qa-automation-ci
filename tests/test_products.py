"""Product inventory and sort scenarios: TC005–TC006."""

import pytest
from playwright.sync_api import expect

from pages.products_page import ProductsPage

pytestmark = pytest.mark.regression


@pytest.mark.smoke
def test_tc005_product_list(products_page: ProductsPage):
    expect(products_page.items.first).to_be_visible()
    names = products_page.names.all_text_contents()
    prices = products_page.price_values()

    assert len(names) > 0
    assert len(names) == len(prices), "Every listed product should have a price"
    assert all(name.strip() for name in names)
    assert all(price > 0 for price in prices)
    assert len(set(names)) == len(names), "Product names should be unique"


def test_tc006_sort_price_low_to_high(products_page: ProductsPage):
    products_page.sort_by_price_low_to_high()
    prices = products_page.price_values()
    assert len(prices) > 1, "Sorting requires at least two products"
    assert prices == sorted(prices), f"Unexpected order: {prices}"
