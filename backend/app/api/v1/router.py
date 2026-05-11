"""Центральный роутер API версии 1.

Агрегирует все эндпоинты приложения и подключает их к общему префиксу.
Используется для централизованного управления версиями и документацией API.
"""

from fastapi import APIRouter

from backend.app.api.v1.endpoints import avg, bbox, hex

api_router = APIRouter()


def register_v1_endpoints() -> None:
    """Регистрирует все эндпоинты версии 1 в главном роутере.

    Каждый модуль эндпоинтов добавляется с соответствующим тегом
    для группировки в автоматически сгенерированной документации.
    """
    api_router.include_router(hex.router, prefix="/hex", tags=["Гексагоны"])
    api_router.include_router(avg.router, prefix="/avg", tags=["Агрегация"])
    api_router.include_router(bbox.router, tags=["Геометрия"])


# Инициализация роутеров при импорте модуля
register_v1_endpoints()
