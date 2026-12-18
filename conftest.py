"""Shared fixtures, configuration."""

import os
import pytest
from playwright.sync_api import Page

from pages.login_page import LoginPage
from pages.products_page import ProductsPage


@pytest.fixture(scope="session")
def app_url() -> str:
    return os.getenv("SAUCEDEMO_BASE_URL", "https://www.saucedemo.com").rstrip("/")


@pytest.fixture
def login_page(page: Page, app_url: str) -> LoginPage:
    login = LoginPage(page, app_url)
    login.open()
    return login


@pytest.fixture
def products_page(login_page: LoginPage) -> ProductsPage:
    login_page.login_demo()
    products = ProductsPage(login_page.page)
    products.assert_loaded()
    return products
