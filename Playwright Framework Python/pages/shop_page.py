from playwright.sync_api import Page


class ShopPage:
    """The product list and the cart."""

    def __init__(self, page: Page):
        self.page = page
        self.cart_badge = page.get_by_test_id("shopping-cart-badge")
        self.item_names = page.get_by_test_id("inventory-item-name")

    def add_to_cart(self, product: str) -> None:
        self.page.get_by_test_id(f"add-to-cart-{product}").click()

    def open_cart(self) -> None:
        self.page.get_by_test_id("shopping-cart-link").click()

    def sort_by_price_low_to_high(self) -> None:
        self.page.get_by_test_id("product-sort-container").select_option("lohi")

    def prices(self) -> list[float]:
        texts = self.page.get_by_test_id("inventory-item-price").all_inner_texts()
        return [float(text.replace("$", "")) for text in texts]
