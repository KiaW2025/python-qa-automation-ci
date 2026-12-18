"""Shopping cart page actions and assertions."""

import re

from playwright.sync_api import Locator, Page, expect


class CartPage:
    def __init__(self, page: Page):
        self.page = page
        self.title = page.locator("[data-test='title']")
        self.items = page.locator("[data-test='inventory-item']")
        self.item_names = page.locator("[data-test='inventory-item-name']")
        self.cart_badge = page.locator("[data-test='shopping-cart-badge']")
        self.checkout_button = page.locator("#checkout")

    def assert_loaded(self) -> None:
        expect(self.page).to_have_url(re.compile(r"/cart\.html$"))
        expect(self.title).to_have_text("Your Cart")

    def item(self, name: str) -> Locator:
        return self.items.filter(
            has=self.page.get_by_text(name, exact=True)
        )

    def remove_product(self, name: str) -> None:
        self.item(name).get_by_role(
            "button", name="Remove", exact=True
        ).click()

    def checkout(self) -> None:
        self.checkout_button.click()
