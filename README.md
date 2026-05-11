![Python](https://img.shields.io/badge/python-3.13-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.136+-green)
![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?logo=docker&logoColor=white)
![H3 Geo](https://img.shields.io/badge/H3-geo-orange)

# Heksagon API

Backend-сервис для работы с геоданными на базе системы гексагональной индексации [H3](https://h3geo.org/).

Предоставляет API для агрегации, фильтрации и экспорта гексагонов с метриками.

---

## Быстрый старт

## Переменные окружения

в корне проект создайте файл .env
```text
GRANIAN_WORKERS=6
```

в корне проекта создайте папку secrets, а в ней файл session_middleware_secret_key.txt
```text
5f36bb2f3497accd8884abde5678efab987654321fedcba
```

### Запуск в режиме разработки (Debug)
```bash
# Сборка и запуск с --reload и логами
docker-compose down
docker compose up --build heksagon-dev
```

### Запуск в режиме прода
```bash
# Сборка и запуск с --reload и логами
docker-compose down
docker compose up --build heksagon-prod
```

### Остановка и удаление
```bash
docker-compose down
```

## Безопасность

### Контейнер запускается с усиленными настройками безопасности:
- Нет shell: Удалены /bin/bash, /bin/sh, /bin/dash — невозможен интерактивный вход
- Non-root пользователь: Приложение работает от UID 1000 (не root)
- Read-only файловая система: Запись возможна только в /tmp и /run (tmpfs)
- Capabilities dropped: Все Linux capabilities отключены, кроме необходимых (CHOWN, SETUID, SETGID)
- No new privileges: Запрещено повышение привилегий через setuid/setgid

### проверка безопасности
```bash
# Попытка получить shell должна завершиться ошибкой:
docker compose exec heksagon-dev bash   # ❌ executable file not found
docker compose exec heksagon-dev sh     # ❌ executable file not found
docker compose exec heksagon-dev dash   # ❌ executable file not found
# Проверка пользователя:
docker compose exec heksagon-dev id
# ✅ uid=1000(appuser) gid=1000(appuser)
```

## API Документация

**После запуска приложение доступно по адресу**
- [Swagger UI](http://localhost:8000/api/docs)
- [ReDoc](http://localhost:8000/api/redoc)

### Основные эндпоинты

**GET /hex — Получить гексагоны по родительскому индексу**
- http://localhost:8000/hex?hex=8711aa648ffffff
- http://localhost:8000/hex?hex=8a11aa648367fff

**GET /avg — Агрегация медианы level по resolution**
- http://localhost:8000/avg?resolution=0
- http://localhost:8000/avg?resolution=12

**GET /bbox — Фильтрация гексагонов внутри полигона**
- http://localhost:8000/bbox?border=56.035953/37.911440,56.280315/37.589786,56.0/37.182514
- http://localhost:8000/bbox?border=56.0/38.0,56.01/38.01,56.02/38.0,56.01/37.99,56.0/38.0
- http://localhost:8000/bbox?border=56.035953/37.911440,56.280315/37.589786,56.280315/37.589786

**GET /bbox_kml — Экспорт в KML для Google Earth / QGIS**
- http://localhost:8000/bbox_kml?border=56.0/38.0,56.01/38.01,56.02/38.0,56.01/37.99,56.0/38.0

### Структура проекта

<details>
  <summary><strong>СТРУКТУРА ПРОЕКТА</strong></summary>

```text
hegsagon/
├── backend
│   ├── app
│   │   ├── api
│   │   │   ├── v1
│   │   │   │   ├── endpoints
│   │   │   │   │   ├── __init__.py
│   │   │   │   │   ├── avg.py
│   │   │   │   │   ├── bbox.py
│   │   │   │   │   └── hex.py
│   │   │   │   ├── schemas
│   │   │   │   │   ├── __init__.py
│   │   │   │   │   ├── avg.py
│   │   │   │   │   ├── bbox.py
│   │   │   │   │   └── hex.py
│   │   │   │   ├── __init__.py
│   │   │   │   ├── deps.py
│   │   │   │   └── router.py
│   │   │   └── __init__.py
│   │   ├── core
│   │   │   ├── __init__.py
│   │   │   ├── config.py
│   │   │   └── exceptions.py
│   │   ├── domain
│   │   │   ├── __init__.py
│   │   │   ├── entities.py
│   │   │   ├── exceptions.py
│   │   │   └── value_objects.py
│   │   ├── infra
│   │   │   ├── adapters
│   │   │   │   ├── __init__.py
│   │   │   │   └── in_memory_repo.py
│   │   │   └── __init__.py
│   │   ├── services
│   │   │   ├── __init__.py
│   │   │   ├── avg_service.py
│   │   │   ├── bbox_service.py
│   │   │   └── hex_service.py
│   │   ├── utils
│   │   │   ├── __init__.py
│   │   │   ├── geometry.py
│   │   │   └── kml_generator.py
│   │   ├── __init__.py
│   │   └── main.py
│   ├── __init__.py
│   └── Dockerfile
├── secrets
│   └── session_middleware_secret_key.txt
├── .env
├── .gitattributes
├── .gitignore
├── .python-version
├── docker-compose.yml
├── main.py
├── pyproject.toml
├── README.md
└── task_backend (v5).md
```

</details>

## Линтеры и форматеры
```text
# Форматирование кода
uv run black .

# Линтинг с автоисправлением
uv run ruff check . --fix

# Глубокая проверка
uv run pylint backend/
```

## Визуализация
Открой полученный .kml файл в:

- [Google Earth Web](https://earth.google.com/web/?spm=a2ty_o01.29997173.0.0.6bfc55fbdsx9ip)
- QGIS
- Любой GIS-совместимой программ

