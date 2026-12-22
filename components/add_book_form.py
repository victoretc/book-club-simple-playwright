from dataclasses import dataclass

import allure
from playwright.sync_api import Locator, Page, expect


@dataclass(frozen=True)
class BookData:
    title: str
    authors: str
    year: str
    description: str
    telegram_link: str
    slug: str


class BookForm:
    ERROR_TEST_IDS = {
        "Название": "book-title-error-text",
        "Авторы": "book-authors-error-text",
        "Год": "publication-year-error-text",
        "Описание книги": "description-error-text",
        "Ссылка на Telegram чат": "telegram-link-error-text",
    }

    def __init__(self, page: Page) -> None:
        self.page = page

        self.title = page.get_by_test_id("add-book-modal-title")
        self.close_button = page.get_by_test_id("add-book-modal-close-button")
        self.form = page.get_by_test_id("add-book-form")
        self.title_input = page.get_by_test_id("book-title-input")
        self.authors_input = page.get_by_test_id("book-authors-input")
        self.year_input = page.get_by_test_id("publication-year-input")
        self.description_input = page.get_by_test_id("description-textarea")
        self.telegram_input = page.get_by_test_id("telegram-link-input")
        self.description_counter = page.get_by_test_id("description-counter-text")
        self.submit_button = page.get_by_test_id("submit-book-button")
        self.server_error = page.get_by_test_id("form-server-error-text")
        self.existing_club_link = page.get_by_test_id("form-existing-club-link")

    def _field_locator(self, label: str) -> Locator:
        return {
            "Название": self.title_input,
            "Авторы": self.authors_input,
            "Год": self.year_input,
            "Описание книги": self.description_input,
            "Ссылка на Telegram чат": self.telegram_input,
        }[label]

    def expect_opened(self) -> None:
        with allure.step('Проверить отображение "Добавить книгу"'):
            expect(self.page.get_by_test_id("add-book-modal")).to_be_visible()
            expect(self.title).to_have_text("Добавить книгу")
            expect(self.form).to_be_visible()

    def expect_closed(self) -> None:
        with allure.step('Проверить скрытие "Добавить книгу"'):
            expect(self.page.get_by_test_id("add-book-modal")).to_be_hidden()

    def close(self) -> None:
        with allure.step('Нажать "Закрыть"'):
            self.close_button.click()

    def press_escape(self) -> None:
        with allure.step('Нажать "Escape"'):
            self.page.keyboard.press("Escape")

    def expect_field_visible(self, label: str) -> None:
        with allure.step(f'Проверить отображение "{label}"'):
            expect(self._field_locator(label)).to_be_visible()

    def expect_submit_button_visible(self) -> None:
        with allure.step('Проверить отображение "Кнопка «Добавить книгу»"'):
            expect(self.submit_button).to_be_visible()
            expect(self.submit_button).to_have_text("Добавить книгу")

    def fill_title(self, value: str) -> None:
        with allure.step(f'Ввести "{value}" в поле "Название"'):
            self.title_input.fill(value)

    def fill_authors(self, value: str) -> None:
        with allure.step(f'Ввести "{value}" в поле "Авторы"'):
            self.authors_input.fill(value)

    def fill_year(self, value: str) -> None:
        with allure.step(f'Ввести "{value}" в поле "Год"'):
            self.year_input.fill(value)

    def fill_description(self, value: str) -> None:
        with allure.step(f'Ввести "{value}" в поле "Описание книги"'):
            self.description_input.fill(value)

    def fill_telegram_link(self, value: str) -> None:
        with allure.step(f'Ввести "{value}" в поле "Ссылка на Telegram чат"'):
            self.telegram_input.fill(value)

    def fill_form(self, book: BookData) -> None:
        self.fill_title(book.title)
        self.fill_authors(book.authors)
        self.fill_year(book.year)
        self.fill_description(book.description)
        self.fill_telegram_link(book.telegram_link)

    def submit(self) -> None:
        with allure.step('Нажать "Добавить книгу"'):
            self.submit_button.click()

    def expect_field_error(self, label: str, error_text: str) -> None:
        error = self.page.get_by_test_id(self.ERROR_TEST_IDS[label])
        with allure.step(f'Проверить отображение "{error_text}"'):
            expect(error).to_be_visible()
            expect(error).to_have_text(error_text)

    def expect_field_error_hidden(self, label: str) -> None:
        error = self.page.get_by_test_id(self.ERROR_TEST_IDS[label])
        with allure.step(f'Проверить скрытие "Ошибка поля «{label}»"'):
            expect(error).to_be_hidden()

    def expect_server_error(self, error_text: str) -> None:
        with allure.step(f'Проверить отображение "{error_text}"'):
            expect(self.server_error).to_be_visible()
            expect(self.server_error).to_contain_text(error_text)

    def expect_existing_club_link(self, expected_href: str) -> None:
        with allure.step('Проверить отображение "Открыть существующий клуб"'):
            expect(self.existing_club_link).to_be_visible()
            expect(self.existing_club_link).to_have_attribute("href", expected_href)

    def click_existing_club_link(self) -> None:
        with allure.step('Нажать "Открыть существующий клуб"'):
            self.existing_club_link.click()

    def expect_description_counter(self, typed_length: int) -> None:
        expected = f"{typed_length} / 10\u00a0000"
        with allure.step(f'Проверить отображение "{typed_length} / 10 000"'):
            expect(self.description_counter).to_have_text(expected)
