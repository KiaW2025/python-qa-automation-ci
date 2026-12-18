"""Authentication scenarios: TC001–TC004 and TC012."""

import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage
from pages.products_page import ProductsPage

pytestmark = pytest.mark.regression


@pytest.mark.smoke
def test_tc001_valid_login(login_page: LoginPage):
    login_page.login_demo()
    ProductsPage(login_page.page).assert_loaded()


@pytest.mark.parametrize(
    "username,password,error",
    [
        pytest.param(
            "invalid_user", "wrong_password",
            "Username and password do not match any user in this service",
            id="TC002-invalid-credentials",
        ),
        pytest.param(
            "", "", "Username is required", id="TC003-empty-fields"
        ),
        pytest.param(
            None, None,
            "Sorry, this user has been locked out",
            id="TC004-locked-account",
        ),
    ],
)
def test_login_rejected(login_page: LoginPage, username, password, error):
    if username is None:
        login_page.login_demo("locked")
    else:
        login_page.login(username, password)
    login_page.assert_error(error)


@pytest.mark.smoke
def test_tc012_logout(products_page: ProductsPage, app_url: str):
    products_page.logout()
    expect(products_page.page).to_have_url(app_url + "/")
    expect(products_page.page.locator("#login-button")).to_be_visible()
