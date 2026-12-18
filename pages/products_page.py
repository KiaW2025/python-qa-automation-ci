"""Product inventory, sorting, navigation and logout actions."""

from decimal import Decimal
import re

from playwright.sync_api import Locator, Page, expect


class ProductsPage:
    def __init__(self, page: Page):
        self.page = page
        self.title = page.locator("[data-test='title']")
        self.items = page.locator("[data-test='inventory-item']")
        self.names = page.locator("[data-test='inventory-item-name']")
        self.prices = page.locator("[data-test='inventory-item-price']")
        self.sort_dropdown = page.locator("[data-test='product-sort-container']")
        self.cart_link = page.locator("[data-test='shopping-cart-link']")
        self.cart_badge = page.locator("[data-test='shopping-cart-badge']")
        self.menu_button = page.locator("#react-burger-menu-btn")
        self.logout_link = page.locator("#logout_sidebar_link")

    def assert_loaded(self) -> None:
        expect(self.page).to_have_url(re.compile(r"/inventory\.html$"))
        expect(self.title).to_have_text("Products")
        expect(self.items.first).to_be_visible()

    def product(self, name: str) -> Locator:
        return self.items.filter(
            has=self.page.get_by_text(name, exact=True)
        )

    def add_product(self, name: str) -> None:
        self.product(name).get_by_role(
            "button", name="Add to cart", exact=True
        ).click()
        expect(
            self.product(name).get_by_role("button", name="Remove", exact=True)
        ).to_be_visible()

    def sort_by_price_low_to_high(self) -> None:
        self.sort_dropdown.select_option("lohi")
        expect(self.sort_dropdown).to_have_value("lohi")

    def price_values(self) -> list[Decimal]:
        return [
            Decimal(value.strip().removeprefix("$"))
            for value in self.prices.all_text_contents()
        ]

    def open_cart(self) -> None:
        self.cart_link.click()

    def logout(self) -> None:
        self.menu_button.click()
        self.logout_link.click()
