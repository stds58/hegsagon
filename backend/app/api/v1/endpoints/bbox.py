"""Эндпоинты для геометрических запросов по полигонам.

Модуль предоставляет HTTP-обработчики для фильтрации гексагонов
по принадлежности к произвольному полигону.
"""

from fastapi import APIRouter, Depends, Response
from fastapi.responses import ORJSONResponse

from backend.app.api.v1.schemas.bbox import PolygonQueryParameters
from backend.app.infra.adapters.in_memory_repo import get_dataset_dependency
from backend.app.services.bbox_service import PolygonFilterService
from backend.app.utils.kml_generator import generate_kml_response

router = APIRouter()


@router.get(
    "/bbox",
    summary="Получить гексагоны внутри полигона",
    description=(
        "Возвращает элементы датасета, гексагоны которых полностью находятся "
        "внутри заданного полигона. Гексагоны, пересекающие границу, исключаются."
    ),
    response_description="Список гексагонов внутри полигона",
)
async def get_hexagons_in_polygon(
    query: PolygonQueryParameters = Depends(),
    dataset: list[list] = Depends(get_dataset_dependency),
) -> list[list]:
    """Обработчик GET-запроса для получения гексагонов внутри полигона.

    Фильтрует датасет, оставляя только гексагоны, все вершины которых
    находятся строго внутри заданного полигона.

    Args:
        query: Параметры запроса с координатами полигона.
        dataset: Исходный датасет гексагонов для фильтрации.

    Returns:
        list[list]: Отфильтрованный список элементов датасета.
    """
    service = PolygonFilterService(dataset)
    border_coordinates = query.get_coordinates()
    return service.filter_by_polygon(border_coordinates)


@router.get(
    "/bbox_kml",
    summary="Получить гексагоны внутри полигона в формате KML",
    description=(
        "Возвращает файл KML с гексагонами, полностью находящимися внутри полигона. "
        "Файл автоматически скачивается браузером."
    ),
    response_class=ORJSONResponse,
)
async def get_hexagons_in_polygon_kml(
    query: PolygonQueryParameters = Depends(),
    dataset: list[list] = Depends(get_dataset_dependency),
) -> Response:
    """Обработчик GET-запроса для получения гексагонов в формате KML.

    Генерирует KML-файл с визуализацией гексагонов для отображения
    в геоинформационных системах (Google Earth, QGIS).

    Args:
        query: Параметры запроса с координатами полигона.
        dataset: Исходный датасет гексагонов для фильтрации.

    Returns:
        Response: HTTP-ответ с файлом KML и заголовками для скачивания.
    """
    service = PolygonFilterService(dataset)
    border_coordinates = query.get_coordinates()
    filtered_hexagons = service.filter_by_polygon(border_coordinates)

    return generate_kml_response(filtered_hexagons, polygon_name="Filtered Hexagons")
