# Pokemon Battle API Tests

Проект автоматизации тестирования API для Pokemon Battle.

## Структура проекта

**pokemonbattle_api_tests/** - корневая директория проекта

- **config/** - конфигурационные файлы
  - `api_config.py` - базовые настройки API (URL, headers)
- **data/** - тестовые данные и константы  
  - `api_constants.py` - константы (ID тренеров, ожидаемые значения)
- **tests/** - тестовые сценарии
  - `test_pokemonbattle_api.py` - основные тесты API
- **helpers/** - вспомогательные функции
- **schemas/** - JSON схемы для валидации
- **venv/** - виртуальное окружение Python
- **.env** - переменные окружения
- **.gitignore** - файлы, игнорируемые git
- **pytest.ini** - конфигурация pytest
- **requirements.txt** - зависимости проекта
- **readme.md** - документация проекта

## Организация тестов

### Разделение по классам
- **TestGetTrainers** - тесты для работы с тренерами (GET запросы)
- **TestPokemons** - тесты для работы с покемонами (GET, POST, PATCH запросы)

### Группы тестов
- **Позитивные тесты** (`@pytest.mark.positive`) - проверяют успешные сценарии
- **Негативные тесты** (`@pytest.mark.negative`) - проверяют обработку ошибок

### Пропуск тестов
- **`@pytest.mark.skip`** - тест полностью пропускается при запуске

### Запуск тестов
```bash
# Все тесты (кроме помеченных skip)
pytest

# По классам
pytest tests/test_pokemonbattle_api.py::TestGetTrainers
pytest tests/test_pokemonbattle_api.py::TestPokemons

# По группам
pytest -m "positive"
pytest -m "negative"

# Только пропущенные тесты
pytest -rs
