"""Геометрические утилиты для работы с полигонами и H3-гексагонами.

Модуль предоставляет функции для проверки принадлежности точек и гексагонов
полигонам с учётом требований задачи (строгое нахождение внутри).
"""

from typing import List, Tuple

import h3


def is_point_strictly_inside_polygon(
    latitude: float,
    longitude: float,
    polygon: List[Tuple[float, float]],
) -> bool:
    """Проверяет, находится ли точка строго внутри полигона.

    Использует алгоритм ray casting. Точки на границе полигона
    считаются находящимися снаружи (соответствует требованию
    "гексагон не должен пересекать границу").

    Алгоритм:
        1. Проводим горизонтальный луч из точки вправо.
        2. Считаем количество пересечений луча с рёбрами полигона.
        3. Нечётное число пересечений = точка внутри.

    Почему используется полуоткрытый интервал:
        - Условие `min < y <= max` исключает точки на нижней границе.
        - Предотвращает двойной учёт пересечений в вершинах.

    Args:
        latitude: Широта точки в градусах.
        longitude: Долгота точки в градусах.
        polygon: Список вершин полигона [(lat, lng), ...].

    Returns:
        bool: True если точка строго внутри полигона, иначе False.
    """
    if len(polygon) < 3:
        return False

    x_point, y_point = longitude, latitude
    inside = False

    previous_x, previous_y = polygon[0][1], polygon[0][0]

    for current_index in range(1, len(polygon) + 1):
        current_x, current_y = (
            polygon[current_index % len(polygon)][1],
            polygon[current_index % len(polygon)][0],
        )

        if _is_ray_intersecting_edge(
            y_point, x_point, previous_y, previous_x, current_y, current_x
        ):
            inside = not inside

        previous_x, previous_y = current_x, current_y

    return inside


def _is_ray_intersecting_edge(
    point_y: float,
    point_x: float,
    edge_y1: float,
    edge_x1: float,
    edge_y2: float,
    edge_x2: float,
) -> bool:
    """Вспомогательная функция: проверяет пересечение луча с ребром.

    Луч направлен горизонтально вправо из точки (point_x, point_y).
    Ребро задано двумя вершинами (edge_x1, edge_y1) и (edge_x2, edge_y2).

    Почему исключены горизонтальные рёбра:
        - Горизонтальный луч не пересекает горизонтальное ребро.
        - Избегает ложных срабатываний при совпадении координат.

    Args:
        point_y: Y-координата точки (широта).
        point_x: X-координата точки (долгота).
        edge_y1: Y-координата первой вершины ребра.
        edge_x1: X-координата первой вершины ребра.
        edge_y2: Y-координата второй вершины ребра.
        edge_x2: X-координата второй вершины ребра.

    Returns:
        bool: True если луч пересекает ребро, иначе False.
    """
    # Точка должна быть в вертикальном диапазоне ребра (полуоткрытый интервал)
    if not (min(edge_y1, edge_y2) < point_y <= max(edge_y1, edge_y2)):
        return False

    # Точка должна быть левее максимального X ребра
    if point_x > max(edge_x1, edge_x2):
        return False

    # Горизонтальные рёбра не пересекают горизонтальный луч
    if edge_y1 == edge_y2:
        return False

    # Вычисляем X-координату пересечения луча с ребром
    x_intersection = (point_y - edge_y1) * (edge_x2 - edge_x1) / (
        edge_y2 - edge_y1
    ) + edge_x1

    # Пересечение есть, если точка левее или на пересечении
    return point_x <= x_intersection


def is_hexagon_fully_inside_polygon(
    h3_index: str,
    polygon: List[Tuple[float, float]],
) -> bool:
    """Проверяет, что гексагон полностью находится внутри полигона.

    Условие выполнения: все 6 вершин гексагона должны быть строго
    внутри полигона (точки на границе не допускаются).

    Почему проверяются все вершины:
        - Гексагон — выпуклый многоугольник.
        - Если все вершины внутри, то и вся фигура внутри.
        - Соответствует требованию "не пересекать границу".

    Args:
        h3_index: Валидный H3-индекс гексагона.
        polygon: Список вершин полигона [(lat, lng), ...].

    Returns:
        bool: True если все вершины гексагона внутри полигона, иначе False.
    """
    boundary = h3.cell_to_boundary(h3_index)

    # Проверяем каждую вершину
    for vertex_lat, vertex_lng in boundary:
        if not is_point_strictly_inside_polygon(vertex_lat, vertex_lng, polygon):
            return False

    return True
