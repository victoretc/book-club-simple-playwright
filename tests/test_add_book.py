import allure
import pytest

FIELD_LABELS = (
    "Название",
    "Авторы",
    "Год",
    "Описание книги",
    "Ссылка на Telegram чат",
)

REQUIRED_ERRORS = {
    "Название": "Укажите название книги",
    "Авторы": "Укажите авторов книги",
    "Год": "Укажите год",
    "Описание книги": "Расскажите о книге и клубе",
    "Ссылка на Telegram чат": "Укажите ссылку на Telegram чат",
}

EXISTING_CLUB_SLUG = "iskusstvo-testirovaniya"
EXISTING_CLUB_TITLE = "Искусство тестирования программ"
EXISTING_CLUB_AUTHORS = "Гленфорд Майерс, Кори Сандлер, и Том Баджетт"


@allure.epic("Каталог книжных клубов")
@allure.feature("Добавить книгу")
class TestBookForm:
    @allure.story("Открытие и закрытие формы")
    @allure.title("Форма добавления книги открывается по кнопке в шапке")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_open_modal_from_header(self, home_page, book_form):
        home_page.open()

        home_page.open_add_book_modal()

        book_form.expect_opened()
        for label in FIELD_LABELS:
            book_form.expect_field_visible(label)
        book_form.expect_submit_button_visible()

    @allure.story("Открытие и закрытие формы")
    @allure.title("Форма добавления книги закрывается по крестику")
    @allure.severity(allure.severity_level.NORMAL)
    def test_close_modal_by_button(self, home_page, book_form):
        home_page.open()
        home_page.open_add_book_modal()

        book_form.close()

        book_form.expect_closed()

    @allure.story("Открытие и закрытие формы")
    @allure.title("Форма добавления книги закрывается клавишей Escape")
    @allure.severity(allure.severity_level.NORMAL)
    def test_close_modal_by_escape(self, home_page, book_form):
        home_page.open()
        home_page.open_add_book_modal()

        book_form.press_escape()

        book_form.expect_closed()

    @allure.story("Открытие и закрытие формы")
    @allure.title("Счётчик символов описания обновляется при вводе")
    @allure.severity(allure.severity_level.MINOR)
    def test_description_counter_updates(self, home_page, book_form):
        home_page.open()
        home_page.open_add_book_modal()

        book_form.fill_description("Тест")

        book_form.expect_description_counter(typed_length=4)


@allure.epic("Каталог книжных клубов")
@allure.feature("Добавить книгу")
class TestAddBookSuccess:
    @allure.story("Успешное добавление книги")
    @allure.title("Книга добавляется в каталог и открывается её страница")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_add_book_success(
        self, home_page, book_form, club_page, toast, book_factory
    ):
        book = book_factory()
        home_page.open()
        home_page.open_add_book_modal()

        book_form.fill_form(book)
        book_form.submit()

        club_page.expect_opened(book.slug)
        toast.expect_message("Клуб добавлен в каталог")
        club_page.expect_title(book.title, book.year)
        club_page.expect_authors(book.authors)
        club_page.expect_description(book.description)
        club_page.expect_telegram_href(book.telegram_link)

    @allure.story("Успешное добавление книги")
    @allure.title("Ссылка Telegram без протокола сохраняется как https")
    @allure.severity(allure.severity_level.NORMAL)
    def test_add_book_normalizes_telegram_link(
        self, home_page, book_form, club_page, book_factory
    ):
        book = book_factory(telegram_link="t.me/book_club_autotest")
        home_page.open()
        home_page.open_add_book_modal()

        book_form.fill_form(book)
        book_form.submit()

        club_page.expect_opened(book.slug)
        club_page.expect_telegram_href("https://t.me/book_club_autotest")

    @allure.story("Граничные значения")
    @allure.title("Книга добавляется с граничным годом публикации {year}")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize(
        "year",
        [
            pytest.param("1000", id="min-year"),
            pytest.param("2100", id="max-year"),
        ],
    )
    def test_add_book_with_boundary_year(
        self, home_page, book_form, club_page, year, book_factory
    ):
        book = book_factory(year=year)
        home_page.open()
        home_page.open_add_book_modal()

        book_form.fill_form(book)
        book_form.submit()

        club_page.expect_opened(book.slug)
        club_page.expect_title(book.title, year)


@allure.epic("Каталог книжных клубов")
@allure.feature("Добавить книгу")
class TestAddBookValidation:
    @allure.story("Валидация формы")
    @allure.title("Пустая форма показывает ошибки обязательных полей")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_empty_form_shows_required_errors(self, home_page, book_form):
        home_page.open()
        home_page.open_add_book_modal()

        book_form.submit()

        book_form.expect_opened()
        for label, error_text in REQUIRED_ERRORS.items():
            book_form.expect_field_error(label, error_text)
        home_page.expect_path("/")

    @allure.story("Валидация формы")
    @allure.title("Название из пробелов не проходит валидацию")
    @allure.severity(allure.severity_level.NORMAL)
    def test_whitespace_only_title_is_rejected(
        self, home_page, book_form, book_factory
    ):
        book = book_factory(title="   ")
        home_page.open()
        home_page.open_add_book_modal()

        book_form.fill_form(book)
        book_form.submit()

        book_form.expect_field_error("Название", "Укажите название книги")
        home_page.expect_path("/")

    @allure.story("Валидация формы")
    @allure.title("Ошибка поля исчезает после ввода корректного значения")
    @allure.severity(allure.severity_level.NORMAL)
    def test_title_error_disappears_after_input(self, home_page, book_form):
        home_page.open()
        home_page.open_add_book_modal()
        book_form.submit()
        book_form.expect_field_error("Название", "Укажите название книги")

        book_form.fill_title("Чистый код")

        book_form.expect_field_error_hidden("Название")

    @allure.story("Валидация формы")
    @allure.title("Некорректный год отклоняется: {error}")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize(
        ("year", "error"),
        [
            pytest.param("20x8", "Год — четыре цифры, например 2024", id="not-a-year"),
            pytest.param("999", "Год — четыре цифры, например 2024", id="three-digits"),
            pytest.param("0999", "Год должен быть от 1000 до 2100", id="below-min"),
            pytest.param("2101", "Год должен быть от 1000 до 2100", id="above-max"),
        ],
    )
    def test_invalid_year_is_rejected(
        self, home_page, book_form, year, error, book_factory
    ):
        book = book_factory(year=year)
        home_page.open()
        home_page.open_add_book_modal()

        book_form.fill_form(book)
        book_form.submit()

        book_form.expect_field_error("Год", error)
        home_page.expect_path("/")

    @allure.story("Валидация формы")
    @allure.title("Некорректная ссылка Telegram отклоняется: {link}")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize(
        "link",
        [
            pytest.param("просто текст", id="plain-text"),
            pytest.param("ftp://t.me/chat", id="unsupported-scheme"),
        ],
    )
    def test_invalid_telegram_link_is_rejected(
        self, home_page, book_form, link, book_factory
    ):
        book = book_factory(telegram_link=link)
        home_page.open()
        home_page.open_add_book_modal()

        book_form.fill_form(book)
        book_form.submit()

        book_form.expect_field_error(
            "Ссылка на Telegram чат", "Ссылка должна начинаться с https://"
        )
        home_page.expect_path("/")


@allure.epic("Каталог книжных клубов")
@allure.feature("Добавить книгу")
class TestAddBookServerErrors:
    @allure.story("Обработка ошибок сервера")
    @allure.title(
        "Повторное добавление книги показывает ошибку и ссылку на существующий клуб"
    )
    @allure.severity(allure.severity_level.CRITICAL)
    def test_duplicate_book_shows_server_error(
        self, home_page, book_form, club_page, book_factory
    ):
        book = book_factory(
            title=EXISTING_CLUB_TITLE,
            authors=EXISTING_CLUB_AUTHORS,
        )
        home_page.open()
        home_page.open_add_book_modal()

        book_form.fill_form(book)
        book_form.submit()

        book_form.expect_server_error("Клуб уже существует")
        book_form.expect_existing_club_link(f"/clubs/{EXISTING_CLUB_SLUG}")

        book_form.click_existing_club_link()

        club_page.expect_opened(EXISTING_CLUB_SLUG)
        club_page.expect_title(EXISTING_CLUB_TITLE, "2020")
        club_page.expect_authors(EXISTING_CLUB_AUTHORS)
