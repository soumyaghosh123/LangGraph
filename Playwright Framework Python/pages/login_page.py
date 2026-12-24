from playwright.sync_api import Page, expect

from pages.shop_page import ShopPage

PASSWORD = "tta_secret"  # public demo password, shown on the login page


class LoginPage:
    def __init__(self, page: Page):
        self.page = page

    def open(self) -> None:
        self.page.goto("")  # "" means the base_url in pytest.ini
        expect(self.page.get_by_test_id("login-button")).to_be_visible()

    def login_as(self, username: str) -> ShopPage:
        self.page.get_by_test_id("username").fill(username)
        self.page.get_by_test_id("password").fill(PASSWORD)
        self.page.get_by_test_id("login-button").click()
        expect(self.page.get_by_test_id("title")).to_have_text("Products")
        return ShopPage(self.page)
