import allure
from playwright.sync_api import Page, expect


class ToastNotification:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.toast = page.get_by_test_id("toast-notification")
        self.text = page.get_by_test_id("toast-text")

    def expect_message(self, message: str) -> None:
        with allure.step(f'Проверить отображение "{message}"'):
            expect(self.toast).to_be_visible()
            expect(self.text).to_have_text(message)
