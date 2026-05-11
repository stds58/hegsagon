"""Адаптеры инфраструктуры для работы с данными.

Модуль предоставляет реализации репозиториев для доступа к данным,
включая генерацию тестового датасета гексагонов.
"""

import math

import h3


class H3CircleDatasetGenerator:
    """Генератор датасета гексагонов, попадающих в круг заданного радиуса.

    Использует библиотеку H3 для построения полигона круга и получения
    покрывающих его гексагонов указанного разрешения.

    Пример использования:
        >>> generator = H3CircleDatasetGenerator(
        ...     center_lat=56.0,
        ...     center_lng=38.0,
        ...     radius_meters=7000,
        ...     resolution=12,
        ... )
        >>> dataset = generator.fetch()
    """

    _EARTH_RADIUS_METERS = 6_371_000

    def __init__(
        self,
        center_lat: float,
        center_lng: float,
        radius_meters: float,
        resolution: int,
        polygon_points: int = 32,
    ) -> None:
        """Инициализирует генератор параметров круга.

        Args:
            center_lat: Широта центра круга в градусах.
            center_lng: Долгота центра круга в градусах.
            radius_meters: Радиус круга в метрах.
            resolution: Разрешение H3 для генерации гексагонов (0–15).
            polygon_points: Количество точек для аппроксимации круга
                полигоном (больше = точнее, но медленнее).
        """
        self._center_lat = center_lat
        self._center_lng = center_lng
        self._radius_m = radius_meters
        self._resolution = resolution
        self._polygon_points = polygon_points

    def fetch(self) -> list[list]:
        """Генерирует датасет гексагонов внутри круга.

        Возвращает список элементов вида [h3_index: str, level: int, cell_id: int],
        где гексагоны отфильтрованы по точному условию: расстояние от центра
        гексагона до центра круга строго меньше радиуса.

        Returns:
            list[list]: Отфильтрованный датасет гексагонов с метриками.
        """
        candidate_cells = self._fetch_candidate_cells()
        center_point = (self._center_lat, self._center_lng)

        result = []
        for cell_index in candidate_cells:
            cell_center = h3.cell_to_latlng(cell_index)
            distance = h3.great_circle_distance(center_point, cell_center, unit="m")

            if distance < self._radius_m:
                h3_int = int(cell_index, 16)
                level = self._compute_level(h3_int)
                cell_id = self._compute_cell_id(h3_int)
                result.append([cell_index, level, cell_id])

        return result

    def _fetch_candidate_cells(self) -> list[str]:
        """Получает кандидатов гексагонов через полигональную аппроксимацию.

        Строит полигон круга и запрашивает у H3 все ячейки, пересекающие его.
        Дальнейшая фильтрация по точному расстоянию выполняется в `fetch()`.

        Returns:
            list[str]: Список H3-индексов кандидатов.
        """
        polygon = self._build_circle_polygon()
        return h3.polygon_to_cells(polygon, self._resolution)

    def _build_circle_polygon(self) -> h3.LatLngPoly:
        """Строит полигон, аппроксимирующий круг заданного радиуса.

        Использует сферическую геометрию для расчёта координат точек
        окружности с учётом схождения меридианов.

        Returns:
            h3.LatLngPoly: Объект полигона для использования с H3 API.
        """
        radius_rad = self._radius_m / self._EARTH_RADIUS_METERS
        coordinates = []

        for i in range(self._polygon_points):
            angle = 2 * math.pi * i / self._polygon_points

            # Смещение в радианах с коррекцией долготы по широте
            delta_lat = radius_rad * math.cos(angle)
            delta_lng = (
                radius_rad * math.sin(angle) / math.cos(math.radians(self._center_lat))
            )

            point_lat = math.degrees(math.radians(self._center_lat) + delta_lat)
            point_lng = math.degrees(math.radians(self._center_lng) + delta_lng)
            coordinates.append((point_lat, point_lng))

        return h3.LatLngPoly(coordinates)

    @staticmethod
    def _compute_level(h3_int: int) -> int:
        """Вычисляет метрику level по формуле из ТЗ.

        Формула: ((h3_index // 512) % 74) - 120

        Args:
            h3_int: Целочисленное представление H3-индекса.

        Returns:
            int: Значение level в диапазоне [-120, -47].
        """
        base = h3_int // 512
        return (base % 74) - 120

    @staticmethod
    def _compute_cell_id(h3_int: int) -> int:
        """Вычисляет метрику cell_id по формуле из ТЗ.

        Формула: ((h3_index // 512) % 100) + 1

        Args:
            h3_int: Целочисленное представление H3-индекса.

        Returns:
            int: Значение cell_id в диапазоне [1, 100].
        """
        base = h3_int // 512
        return (base % 100) + 1


def get_dataset_dependency() -> list[list]:
    """Dependency-функция для предоставления датасета в эндпоинты.

    Возвращает сгенерированный датасет гексагонов для круга:
    центр (56.0, 38.0), радиус 7 км, разрешение 12.

    Почему используется глобальная инициализация:
        - Датасет генерируется один раз при старте приложения.
        - Избегает повторных вычислений при каждом запросе.
        - Подходит для тестового задания с фиксированными данными.

    Returns:
        list[list]: Датасет формата [h3_index, level, cell_id].
    """
    generator = H3CircleDatasetGenerator(
        center_lat=56.0,
        center_lng=38.0,
        radius_meters=7_000,
        resolution=12,
        polygon_points=32,
    )
    return generator.fetch()
