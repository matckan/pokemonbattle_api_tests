# Pokemon Battle API Tests

Проект автоматизации тестирования API для Pokemon Battle с использованием Allure отчетов.

## Структура проекта

**pokemonbattle_api_tests/** - корневая директория проекта

- **config/** - конфигурационные файлы
  - `api_config.py` - базовые настройки API (URL, headers)
- **data/** - тестовые данные и константы  
  - `api_constants.py` - константы (ID тренеров, ожидаемые значения)
- **tests/** - тестовые сценарии
  - `test_pokemonbattle_api.py` - основные тесты API pokemons
    - `test_lavka_api.py` - тесты lavkaAPI на покупку премиум подписки
- **helpers/** - вспомогательные функции
  - `file_helpers.py` - утилиты для работы с файлами
- **schemas/** - JSON схемы для валидации
- **api_client.py** - кастомный клиент для API с логированием и обработкой rate limiter
- **conftest.py** - фикстуры pytest
- **allure-report/** - сгенерированные HTML отчеты Allure (не включено в git)
- **allure-results/** - сырые результаты тестов для Allure (не включено в git)
- **venv/** - виртуальное окружение Python (не включено в git)
- **.env** - переменные окружения
- **.gitignore** - файлы, игнорируемые git
- **pytest.ini** - конфигурация pytest
- **requirements.txt** - зависимости проекта
- **readme.md** - документация проекта

## Архитектура проекта

### ApiClient - кастомный клиент для API
Файл `api_client.py` содержит класс `ApiClient`, который:
- Оборачивает стандартные методы requests (GET, POST, PATCH, PUT)
- **Автоматически логирует все API вызовы** в Allure отчет
- **Обрабатывает rate limiter** (автоматические повторные попытки при ошибке 429/400)
- Добавляет шаги Allure для каждого вызова API

### Организация тестов

#### Разделение по классам:
- **TestGetTrainers** - тесты для работы с тренерами (GET запросы)
  - Фильтрация по городу
  - Получение по ID (валидные/невалидные)
  - Сортировка по уровню
  
- **TestPokemons** - тесты для работы с покемонами
  - Создание покемонов (POST)
  - Нокаут покемонов (POST)
  - Обновление имени покемона (PATCH)
  
- **TestBattles** - тесты для работы с битвами (GET запросы)
  
- **TestAchievements** - тесты для работы с достижениями (GET запросы)

#### Группы тестов:
- **Позитивные тесты** - проверяют успешные сценарии
- **Негативные тесты** (`@pytest.mark.negative`) - проверяют обработку ошибок

## Allure отчеты

### Логирование API вызовов
Каждый API вызов автоматически логируется в Allure отчет с деталями:
- URL запроса
- Метод (GET/POST/PATCH и т.д.)
- Заголовки запроса
- Тело запроса (если есть)
- Код ответа (HTTP status)
- Заголовки ответа
- Тело ответа

### Декораторы Allure:
- `@allure.suite("Название сюита")` - группировка тестов в отчете
- `@allure.title("Человекочитаемое название теста")` - название теста в отчете
- `@allure.step("Описание шага")` - детализация шагов теста

### Генерация отчетов

### Запуск тестов с генерацией Allure результатов:
```bash
pytest --alluredir=./allure-results
```
### Генерация HTML отчета:
# Создать единый HTML файл
allure generate --clean --single-file allure-results/

# Или запустить локальный сервер
allure serve allure-results/

### Запуск тестов:
# Все тесты
pytest

# С генерацией Allure результатов
pytest --alluredir=./allure-results

# Конкретный класс тестов
pytest tests/test_pokemonbattle_api.py::TestGetTrainers

# По маркерам
pytest -m "negative"

### Генерация и просмотр отчетов:
# Генерация отчета
allure generate --clean --single-file allure-results/

# Просмотр в браузере
allure open allure-report/
