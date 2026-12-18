"""Add and remove cart items: TC007–TC009."""

import pytest
from playwright.sync_api import expect

from pages.cart_page import CartPage
from pages.products_page import ProductsPage

pytestmark = pytest.mark.regression

BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"


@pytest.mark.smoke
def test_tc007_add_to_cart(products_page: ProductsPage):
    products_page.add_product(BACKPACK)
    expect(products_page.cart_badge).to_have_text("1")

    products_page.open_cart()
    cart = CartPage(products_page.page)
    cart.assert_loaded()
    expect(cart.item_names).to_have_text([BACKPACK])


def test_tc008_remove_from_cart(products_page: ProductsPage):
    products_page.add_product(BACKPACK)
    products_page.open_cart()
    cart = CartPage(products_page.page)
    cart.assert_loaded()

    cart.remove_product(BACKPACK)
    expect(cart.items).to_have_count(0)
    expect(cart.cart_badge).to_have_count(0)


def test_tc009_add_multiple_products(products_page: ProductsPage):
    products_page.add_product(BACKPACK)
    products_page.add_product(BIKE_LIGHT)
    expect(products_page.cart_badge).to_have_text("2")

    products_page.open_cart()
    cart = CartPage(products_page.page)
    cart.assert_loaded()
    expect(cart.items).to_have_count(2)
    assert set(cart.item_names.all_text_contents()) == {BACKPACK, BIKE_LIGHT}
