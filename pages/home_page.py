from playwright.sync_api import Page

from components.header import Header
from pages.navigation import expect_path, open_path


class HomePage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.header = Header(page)

    def open(self) -> None:
        open_path(self.page, "/")

    def open_add_book_modal(self) -> None:
        self.header.click_add_book_button()

    def expect_path(self, path: str) -> None:
        expect_path(self.page, path)
