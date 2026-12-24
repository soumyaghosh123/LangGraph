import pytest
from playwright.sync_api import Page, expect

from pages.login_page import LoginPage

expect.set_options(timeout=5_000)


@pytest.fixture(scope="session", autouse=True)
def use_data_test_attribute(playwright):
    # TTA Cart marks elements with data-test, not Playwright's default data-testid
    playwright.selectors.set_test_id_attribute("data-test")


@pytest.fixture
def login_page(page: Page) -> LoginPage:
    # Opening the site happens here, not in the test. If the site is down,
    # pytest reports an "error" (setup problem) and not a "failure" (bug).
    login_page = LoginPage(page)
    login_page.open()
    return login_page
