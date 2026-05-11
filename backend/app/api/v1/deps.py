"""Зависимости (dependencies) для эндпоинтов API.

Модуль содержит функции-зависимости FastAPI для внедрения
сервисов, репозиториев и других компонентов в обработчики запросов.
"""

from typing import Callable

from fastapi import Depends


def get_dataset_repository() -> Callable[[], list[list]]:
    """Возвращает зависимость для получения датасета гексагонов.

    Функция-фабрика создаёт зависимость FastAPI, которая предоставляет
    доступ к репозиторию данных для использования в эндпоинтах.

    Returns:
        Callable: Функция-зависимость, возвращающая датасет.
    """
    from backend.app.infra.adapters.in_memory_repo import get_dataset_dependency

    return Depends(get_dataset_dependency)
