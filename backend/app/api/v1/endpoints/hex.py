"""Эндпоинты для работы с гексагонами по H3-индексу.

Модуль предоставляет HTTP-обработчики для получения данных гексагонов,
принадлежащих родительскому гексагону заданного разрешения.
"""

from fastapi import APIRouter, Depends

from backend.app.api.v1.schemas.hex import HexQueryParameters
from backend.app.infra.adapters.in_memory_repo import get_dataset_dependency
from backend.app.services.hex_service import HexAggregationService

router = APIRouter()


@router.get(
    "",
    summary="Получить гексагоны по родительскому индексу",
    description=(
        "Возвращает элементы датасета, чьи H3-индексы являются потомками "
        "указанного родительского гексагона. Результат: список [h3_index, level, cell_id]."
    ),
    response_description="Список гексагонов, входящих в родительский",
)
async def get_hexagons_by_parent(
    query: HexQueryParameters = Depends(),
    dataset: list[list] = Depends(get_dataset_dependency),
) -> list[list]:
    """Обработчик GET-запроса для получения гексагонов по родительскому H3-индексу.

    Args:
        query: Валидированные параметры запроса, содержащие H3-индекс.
        dataset: Зависимость, предоставляющая исходный датасет гексагонов.

    Returns:
        list[list]: Список элементов вида [h3_index: str, level: int, cell_id: int],
        принадлежащих родительскому гексагону.
    """
    service = HexAggregationService(dataset)
    return service.find_children_by_parent_hex(query.hex)
