"""Checkout information, order overview and completion pages."""

import re
from playwright.sync_api import Page, expect


class CheckoutPage:
    def __init__(self, page: Page):
        self.page = page
        self.title = page.locator("[data-test='title']")
        self.first_name = page.locator("#first-name")
        self.last_name = page.locator("#last-name")
        self.postal_code = page.locator("#postal-code")
        self.continue_button = page.locator("#continue")
        self.error = page.locator("[data-test='error']")
        self.order_names = page.locator("[data-test='inventory-item-name']")
        self.total = page.locator("[data-test='total-label']")
        self.finish_button = page.locator("#finish")
        self.confirmation = page.locator("[data-test='complete-header']")

    def assert_information_page(self) -> None:
        expect(self.page).to_have_url(re.compile(r"/checkout-step-one\.html$"))
        expect(self.title).to_have_text("Checkout: Your Information")

    def enter_information(
        self, first_name: str, last_name: str, postal_code: str
    ) -> None:
        self.first_name.fill(first_name)
        self.last_name.fill(last_name)
        self.postal_code.fill(postal_code)

    def continue_checkout(self) -> None:
        self.continue_button.click()

    def assert_overview(self, product_name: str) -> None:
        expect(self.page).to_have_url(re.compile(r"/checkout-step-two\.html$"))
        expect(self.title).to_have_text("Checkout: Overview")
        expect(self.order_names).to_have_text([product_name])
        expect(self.total).to_be_visible()

    def finish(self) -> None:
        self.finish_button.click()

    def assert_order_complete(self) -> None:
        expect(self.page).to_have_url(re.compile(r"/checkout-complete\.html$"))
        expect(self.confirmation).to_have_text("Thank you for your order!")

    def assert_validation_error(self, message: str) -> None:
        expect(self.error).to_contain_text(message)
        self.assert_information_page()
