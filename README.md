# Online Trading Platform

Платформа для управления сетью по продаже электроники с иерархической структурой.

## Функциональность

### Основные возможности
- **Управление сетью**: Иерархическая структура из заводов, розничных сетей и ИП
- **CRUD операции**: Полное управление поставщиками через API
- **Админ-панель**: Удобное управление данными через Django Admin
- **Фильтрация**: Фильтрация поставщиков по стране
- **Безопасность**: Доступ к API только для активных сотрудников

### Бизнес-логика
- Заводы (уровень 0) не имеют поставщиков и задолженности
- Розничные сети и ИП должны иметь поставщиков
- Задолженность нельзя обновлять через API
- Запрещено удаление поставщиков, на которых ссылаются другие элементы

## Технологии

- **Python 3.13**
- **Django 5.2**
- **Django REST Framework 3.10+**
- **PostgreSQL 10+**
- **Poetry** (управление зависимостями)
- **DjangoFilterBackend, SearchFilter, OrderingFilter** (фильтрация в API)???
- **mypy** (статическая типизация)???

## Установка и запуск

### Предварительные требования
- Python 3.13+
- PostgreSQL 10+
- Poetry

### 1. Клонирование репозитория
```
git clone https://github.com/Nefertitu/online_trading_platform
cd online_trading_platform
```

2. Установка зависимостей
```
poetry install
```
3. Настройка базы данных

### Создание БД в PostgreSQL
```
sudo -u postgres createdb online_trading_platform
```
### Миграции

* Создание миграций
```
poetry run python manage.py makemigrations
```
* Применение миграций
```
poetry run python manage.py migrate
```

### Фикстуры данных

* Создание фикстур из существующих данных

- Создать фикстуры для всех моделей
```
python manage.py dumpdata employees.Employee --indent 2 > fixtures/employees.json
python manage.py dumpdata network.Contact --indent 2 > fixtures/contacts.json
python manage.py dumpdata network.Product --indent 2 > fixtures/products.json
python manage.py dumpdata network.NetworkElement --indent 2 > fixtures/network_elements.json
```
4. Создание суперпользователя
```
poetry run python manage.py csu
```
5. Запуск сервера
```
poetry run python manage.py runserver
```
## API Endpoints
Поставщики (Network Elements):
- GET /api/network/ - список поставщиков
- POST /api/network/ - создание поставщика
- GET /api/network/{id}/ - детали поставщика
- PUT/PATCH /api/network/{id}/ - обновление поставщика
- DELETE /api/network/{id}/ - удаление поставщика

Фильтрация:
- GET /api/network/?contacts__country=Russia - фильтрация по стране

## Модели данных
1. NetworkElement (Поставщик):
- Название, тип (завод/розница/ИП)
- Контакты (email, адрес)
- Продукты
- Поставщик (ссылка на другого поставщика)
- Задолженность (read-only через API)
- Дата создания

2. Contact (Контакты):
- Email (уникальный)
- Страна, город, улица, дом

3. Product (Продукты):
- Наименование, модель
- Дата выхода на рынок

4. Employee (Сотрудник)- приложение `network`:
Кастомная модель пользователя на основе email

## Права доступа
- Только активные сотрудники имеют доступ к API
- Суперпользователи видят всех сотрудников
- Обычные сотрудники видят только свой профиль

## Тестирование

* Запуск всех тестов
```
poetry run python manage.py test
```

* Запуск тестов с покрытием
```
poetry run coverage run manage.py test
poetry run coverage report
```
* Тестовые сценарии
- Создание элементов сети с валидацией
- Проверка бизнес-правил (заводы без поставщиков и т.д.)
- Тесты прав доступа
- Фильтрация по стране

* Итоги тестирования

Name                                                                                Stmts   Miss  Cover
-------------------------------------------------------------------------------------------------------
config/__init__.py                                                                      0      0   100%
config/settings.py                                                                     25      0   100%
config/urls.py                                                                          4      0   100%
employees/__init__.py                                                                   0      0   100%
employees/admin.py                                                                      7      0   100%
employees/apps.py                                                                       4      0   100%
employees/management/__init__.py                                                        0      0   100%
employees/management/commands/__init__.py                                               0      0   100%
employees/migrations/0001_initial.py                                                    7      0   100%
employees/migrations/__init__.py                                                        0      0   100%
employees/models.py                                                                    24      2    92%
employees/permissions.py                                                                8      0   100%
employees/serializers.py                                                               24      1    96%
employees/tests.py                                                                     51      4    92%
employees/urls.py                                                                      11      0   100%
employees/views.py                                                                     25      2    92%
manage.py                                                                              11      2    82%
network/__init__.py                                                                     0      0   100%
network/admin.py                                                                       44     15    66%
network/apps.py                                                                         4      0   100%
network/migrations/0001_initial.py                                                      6      0   100%
network/migrations/0002_contact_name_networkelement_debt_non_negative_and_more.py       4      0   100%
network/migrations/0003_alter_contact_name.py                                           4      0   100%
network/migrations/0004_alter_product_model.py                                          4      0   100%
network/migrations/0005_networkelement_unique_factory_name_and_more.py                  4      0   100%
network/migrations/0006_alter_networkelement_supplier.py                                5      0   100%
network/migrations/0007_networkelement_check_debt_validation.py                         4      0   100%
network/migrations/__init__.py                                                          0      0   100%
network/models.py                                                                      53      3    94%
network/serializers.py                                                                 56      3    95%
network/tests.py                                                                      248      1    99%
network/urls.py                                                                         8      0   100%
network/validators.py                                                                  21      0   100%
network/views.py                                                                       44      4    91%
-------------------------------------------------------------------------------------------------------
TOTAL                                                                                 710     37    95%


## Структура проекта

online_trading_platform/
├── network/          # Основное приложение
├── employees/        # Управление сотрудниками
└── config/           # Настройки проекта

## Особенности реализации
* Валидации:
- Запрет обновления задолженности через API
- Проверка уникальности поставщиков
- Валидация уровней иерархии
- Проверка бизнес-правил

* Безопасность:
- Read-only поле `debt` в API
- Защита от удаления связанных поставщиков
- Permission для активных сотрудников

* Производительность:
- Оптимизированные запросы к БД
- Правильные связи между моделями
- Эффективная фильтрация

## Администрирование
- Доступ к админ-панели: http://localhost:8000/admin/

* Возможности админки:
- Управление всеми моделями
- Фильтрация по городу
- Быстрые действия (очистка задолженности)
- Валидация данных при сохранении


## Примеры запросов API

1. Создание завода
```
json
POST /api/network/
{
    "name": "Завод Электроника",
    "element_type": "factory",
    "contacts": "Контакты завода",
    "products": ["Модель X", "Модель Y"]
}
```
2. Создание розничной сети
```
json
POST /api/network/
{
    "name": "Сеть Техномир", 
    "element_type": "retail",
    "contacts": "Контакты сети",
    "products": ["Модель X"],
    "supplier": "Завод Электроника"
    "debt": 10000.00
}
```


## Лицензия
Этот проект лицензирован по [лицензии MIT]


## Разработчик
[Казорина Ольга - https://github.com/Nefertitu/]