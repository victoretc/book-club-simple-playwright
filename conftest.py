import os

import allure
import pytest
from mimesis import Field
from mimesis.locales import Locale
from mimesis.random import Random
from slugify import slugify

from components.add_book_form import BookData, BookForm
from components.toast_notification import ToastNotification
from pages.club_page import ClubPage
from pages.home_page import HomePage

BASE_URL = os.getenv("BASE_URL", "http://localhost:5173")

_ru = Field(Locale.RU)
_en = Field(Locale.EN)


@pytest.fixture
def book_factory():
    def make_book(
        *,
        title: str | None = None,
        authors: str | None = None,
        year: str | None = None,
        description: str | None = None,
        telegram_link: str | None = None,
        slug: str | None = None,
    ) -> BookData:
        suffix = Random().generate_string_by_mask("@@@@####").lower()
        if title is None:
            title = f"{' '.join(_en('text.words', quantity=3)).title()} {suffix}"
        return BookData(
            title=title,
            authors=authors if authors is not None else _ru("person.full_name"),
            year=(
                year
                if year is not None
                else str(_ru("datetime.year", minimum=1950, maximum=2024))
            ),
            description=(
                description if description is not None else _ru("text.sentence")
            ),
            telegram_link=(
                telegram_link
                if telegram_link is not None
                else f"https://t.me/{_en('internet.slug').split('-')[0]}_{suffix}"
            ),
            slug=slug if slug is not None else slugify(title),
        )

    return make_book


@pytest.fixture
def home_page(page) -> HomePage:
    return HomePage(page)


@pytest.fixture
def club_page(page) -> ClubPage:
    return ClubPage(page)


@pytest.fixture
def book_form(page) -> BookForm:
    return BookForm(page)


@pytest.fixture
def toast(page) -> ToastNotification:
    return ToastNotification(page)


@pytest.fixture(scope="session")
def base_url() -> str:
    return BASE_URL


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "base_url": BASE_URL,
        "viewport": {"width": 1280, "height": 720},
    }


@pytest.fixture(autouse=True)
def attach_artifacts(page, context, output_path):
    yield
    allure.attach(page.screenshot(), "Скриншот", allure.attachment_type.PNG)
    context.close()
    if video := page.video:
        video_path = os.path.join(output_path, "video.webm")
        video.save_as(video_path)
        allure.attach.file(video_path, "Видео", allure.attachment_type.WEBM)
