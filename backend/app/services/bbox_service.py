"""Сервисы для геометрической фильтрации гексагонов.

Модуль содержит бизнес-логику проверки принадлежности гексагонов
произвольным полигонам.
"""

from typing import List, Tuple

import h3

from backend.app.utils.geometry import is_hexagon_fully_inside_polygon


class PolygonFilterService:
    """Сервис для фильтрации гексагонов по строгому признаку нахождения внутри полигона.

    Использует двухступенчатую фильтрацию:
    1. Быстрая проверка центра гексагона через Bounding Box (отсеивает ~90% данных).
    2. Точная проверка всех 6 вершин гексагона (для оставшихся ~10%).

    Этот подход эффективнее полного перебора без BBox и легче, чем использование
    h3.polygon_to_cells для небольших и средних полигонов.
    """

    def __init__(self, dataset: list[list]) -> None:
        """Инициализирует сервис с исходным датасетом.

        Args:
            dataset: Список гексагонов формата [h3_index: str, level: int, cell_id: int].
        """
        self._dataset = dataset

    def filter_by_polygon(
        self, border_coordinates: List[Tuple[float, float]]
    ) -> list[list]:
        """Возвращает гексагоны, целиком находящиеся внутри заданного полигона.

        Алгоритм:
            1. Вычисляет ограничивающий прямоугольник (Bounding Box) полигона.
            2. Итерирует по датасету.
            3. Отсеивает гексагоны, центр которых вне Bounding Box.
            4. Для остальных проверяет принадлежность всех вершин полигону.

        Args:
            border_coordinates: Список координат вершин полигона [(lat, lng), ...].

        Returns:
            list[list]: Список гексагонов, полностью находящихся внутри полигона.
        """
        if len(border_coordinates) < 3:
            return []

        # 1. Вычисляем Bounding Box полигона
        lats = [coord[0] for coord in border_coordinates]
        lngs = [coord[1] for coord in border_coordinates]
        min_lat, max_lat = min(lats), max(lats)
        min_lng, max_lng = min(lngs), max(lngs)

        result = []

        # 2. Фильтрация датасета
        for item in self._dataset:
            hex_index = item[0]

            # Быстрая проверка: центр гексагона должен быть внутри Bounding Box
            center_lat, center_lng = h3.cell_to_latlng(hex_index)

            # Используем строгие неравенства для быстрого отсева
            if not (
                min_lat <= center_lat <= max_lat and min_lng <= center_lng <= max_lng
            ):
                continue

            # Точная проверка: все вершины гексагона должны быть внутри полигона
            if is_hexagon_fully_inside_polygon(hex_index, border_coordinates):
                result.append(item)

        return result
