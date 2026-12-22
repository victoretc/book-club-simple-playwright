# book-club-simple-playwright

Автотесты на функционал «Добавить книгу» для приложения http://localhost:5174.

## Запуск

```bash
poetry install
poetry run playwright install chromium
poetry run pytest
allure serve allure-results
```

Базовый URL можно переопределить переменной окружения `BASE_URL`.
К каждому тесту в Allure прикладываются скриншот и видеозапись.
