"""Login page locators and actions."""

from playwright.sync_api import Page, expect


class LoginPage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url.rstrip("/")
        self.username = page.locator("#user-name")
        self.password = page.locator("#password")
        self.login_button = page.locator("#login-button")
        self.error = page.locator("[data-test='error']")

    def open(self) -> None:
        self.page.goto(self.base_url + "/")
        expect(self.login_button).to_be_visible()

    def login(self, username: str, password: str) -> None:
        self.username.fill(username)
        self.password.fill(password)
        self.login_button.click()

    def login_demo(self, account: str = "standard") -> None:
        """Use the public accounts displayed by the demo site."""
        users = self.page.locator("#login_credentials").inner_text().splitlines()
        matches = [user.strip() for user in users if user.strip().startswith(account + "_")]
        if len(matches) != 1:
            raise AssertionError(f"Expected one {account} demo account")
        password = self.page.locator(".login_password").inner_text().splitlines()[-1].strip()
        self.login(matches[0], password)

    def assert_error(self, message: str) -> None:
        expect(self.error).to_contain_text(message)
        expect(self.login_button).to_be_visible()
