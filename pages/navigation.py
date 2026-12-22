import re

import allure
from playwright.sync_api import Page, expect


def open_path(page: Page, path: str) -> None:
    with allure.step(f'Перейти на страницу "{path}"'):
        page.goto(path)
        page.get_by_test_id("splash-screen").wait_for(state="hidden")


def expect_path(page: Page, path: str) -> None:
    with allure.step(f'Проверить переход на страницу "{path}"'):
        expect(page).to_have_url(re.compile(rf"{re.escape(path)}$"))
