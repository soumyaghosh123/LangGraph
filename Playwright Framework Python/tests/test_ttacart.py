import pytest
from playwright.sync_api import expect


def test_add_to_cart(login_page):
    """PASSES: standard_user has no bugs."""
    shop = login_page.login_as("standard_user")
    shop.add_to_cart("tta-bike-light")
    shop.add_to_cart("tta-practice-backpack")
    shop.open_cart()
    expect(shop.item_names).to_have_text(["TTA Bike Light", "TTA Practice Backpack"])


def test_sort_by_price(login_page):
    """FAILS: the site ignores sorting for problem_user (a real bug)."""
    shop = login_page.login_as("problem_user")
    shop.sort_by_price_low_to_high()
    prices = shop.prices()
    assert prices == sorted(prices), f"Prices are not low to high: {prices}"


# One run can't show that a test is flaky, so this one runs 8 times.
@pytest.mark.parametrize("attempt", range(1, 9))
def test_add_to_cart_unstable(login_page, attempt):
    """FLAKY: for error_user the site randomly ignores some "Add to cart" clicks."""
    shop = login_page.login_as("error_user")
    shop.add_to_cart("tta-bike-light")
    shop.add_to_cart("tta-practice-backpack")
    expect(shop.cart_badge).to_have_text("2", timeout=1_000)
