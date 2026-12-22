import allure
from playwright.sync_api import Page


class Header:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.add_book_button = page.get_by_test_id("header-add-book-button")

    def click_add_book_button(self) -> None:
        with allure.step('Нажать "Добавить книгу"'):
            self.add_book_button.click()
