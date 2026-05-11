"""Эндпоинты для агрегации метрик гексагонов.

Модуль предоставляет HTTP-обработчики для вычисления статистических
показателей (медиана) по группам гексагонов.
"""

from fastapi import APIRouter, Depends

from backend.app.api.v1.schemas.avg import AggregationQueryParameters
from backend.app.infra.adapters.in_memory_repo import get_dataset_dependency
from backend.app.services.avg_service import HexagonAggregationService

router = APIRouter()


@router.get(
    "",
    summary="Получить медианные значения level по cell_id для заданного разрешения",
    description=(
        "Возвращает массив гексагонов заданного разрешения с медианным level, "
        "сгруппированным по cell_id. Медиана округляется вниз (floor)."
    ),
    response_description="Список [parent_hex, median_level, cell_id]",
)
async def get_aggregated_hexagons(
    query: AggregationQueryParameters = Depends(),
    dataset: list[list] = Depends(get_dataset_dependency),
) -> list[list]:
    """Обработчик GET-запроса для агрегации метрик гексагонов.

    Вычисляет медианное значение level для каждой группы гексагонов,
    объединённых по родительскому индексу и cell_id.

    Args:
        query: Параметры запроса с целевым разрешением агрегации.
        dataset: Исходный датасет гексагонов для обработки.

    Returns:
        list[list]: Список элементов [parent_hex: str, median_level: int, cell_id: int].
    """
    service = HexagonAggregationService(dataset)
    return service.compute_median_levels_by_resolution(query.resolution)
