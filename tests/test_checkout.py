"""Order completion and required-field validation: TC010–TC011."""

import pytest

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.products_page import ProductsPage

pytestmark = pytest.mark.regression
PRODUCT = "Sauce Labs Backpack"


@pytest.fixture
def checkout_page(products_page: ProductsPage) -> CheckoutPage:
    products_page.add_product(PRODUCT)
    products_page.open_cart()
    cart = CartPage(products_page.page)
    cart.assert_loaded()
    cart.checkout()

    checkout = CheckoutPage(products_page.page)
    checkout.assert_information_page()
    return checkout


@pytest.mark.smoke
def test_tc010_successful_checkout(checkout_page: CheckoutPage):
    checkout_page.enter_information("Test", "Customer", "12345")
    checkout_page.continue_checkout()
    checkout_page.assert_overview(PRODUCT)

    checkout_page.finish()
    checkout_page.assert_order_complete()


def test_tc011_checkout_missing_information(checkout_page: CheckoutPage):
    checkout_page.enter_information("", "Customer", "12345")
    checkout_page.continue_checkout()
    checkout_page.assert_validation_error("First Name is required")
