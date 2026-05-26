# Task Management API

FastAPI-приложение для управления задачами с WebSocket-чатом и ролевой моделью доступа.

## Стек технологий

- Python 3.12
- FastAPI + Pydantic
- Uvicorn
- Pytest + HTTPX (TestClient)
- Docker + Docker Compose

## Структура проекта

```
├── app/
│   ├── __init__.py
│   ├── main.py              # Точка входа, инициализация FastAPI
│   ├── dependencies.py      # DI-зависимости (пользователи, хранилище)
│   ├── schemas.py           # Pydantic-модели
│   ├── storage.py           # In-Memory хранилище + RoomManager
│   └── routers/
│       ├── __init__.py
│       ├── tasks.py         # CRUD задач (/tasks)
│       ├── users.py         # Профили (/users)
│       ├── admin.py         # Админ-панель (/admin)
│       └── websocket.py     # WebSocket-комнаты (/ws)
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # Фикстуры (client, headers)
│   ├── test_tasks.py        # Тесты задач + health
│   ├── test_websocket.py    # Тесты WebSocket
│   └── test_dependencies.py # Тесты прав доступа
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── requirements.txt
└── README.md
```

## Быстрый старт

### 1. Виртуальное окружение и зависимости

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

### 2. Запуск приложения

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Приложение доступно по адресу: http://localhost:8000

Swagger UI: http://localhost:8000/docs

### 3. Запуск тестов

```bash
pytest tests/ -v
```

### 4. Docker

```bash
docker compose up --build
```

Приложение будет доступно на порту 8000.

## API Endpoints

### Health Check
| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/health` | Статус приложения |

### Задачи (тег `tasks`)
| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/tasks/` | Создать задачу |
| GET | `/tasks/` | Список задач (с фильтрами) |
| GET | `/tasks/{id}` | Получить задачу |
| PATCH | `/tasks/{id}/status` | Изменить статус |
| DELETE | `/tasks/{id}` | Удалить задачу |

### Пользователи (тег `users`)
| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/users/me` | Текущий пользователь |
| GET | `/users/{id}` | Данные пользователя |

### Администрирование (тег `admin`)
| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/admin/stats` | Статистика по задачам |
| DELETE | `/admin/tasks/{id}` | Удалить любую задачу |

### WebSocket
| Метод | Путь | Описание |
|-------|------|----------|
| WS | `/ws/rooms/{room_id}?username=...` | Подключение к комнате |
| GET | `/rooms/{room_id}/users` | Список пользователей комнаты |

## Аутентификация

Все защищённые эндпоинты требуют заголовки:
- `X-User-Id`: ID пользователя (обязательный)
- `X-User-Role`: `user` или `admin` (по умолчанию `user`)

## Переменные окружения

| Переменная | Описание | По умолчанию |
|-----------|----------|--------------|
| `APP_ENV` | Окружение (local/docker) | `local` |
