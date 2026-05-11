"""Pydantic-схемы для валидации запросов к эндпоинту /bbox.

Модуль содержит модели для парсинга и проверки геометрических параметров полигонов.
"""

from typing import List, Tuple

from pydantic import BaseModel, Field, field_validator, model_validator

from backend.app.core.exceptions import InvalidPolygonError


class PolygonQueryParameters(BaseModel):
    """Параметры запроса для фильтрации гексагонов по полигону.

    Attributes:
        border: Строка с координатами полигона в формате "lat/lng,lat/lng,...".
    """

    border: str = Field(
        ...,
        description="Координаты полигона в формате 'lat/lng,lat/lng,...'",
        examples=["56.035953/37.911440,56.280315/37.589786,56.0/37.182514"],
    )

    # Внутреннее хранилище распарсенных координат
    _parsed_coordinates: List[Tuple[float, float]] = None

    @field_validator("border")
    @classmethod
    def validate_border_not_empty(cls, value: str) -> str:
        """Проверяет, что параметр border не пустой.

        Args:
            value: Строковое значение параметра border.

        Returns:
            str: Оригинальное значение, если не пустое.

        Raises:
            InvalidPolygonError: Если строка пустая или содержит только пробелы.
        """
        if not value or not value.strip():
            raise InvalidPolygonError("Параметр border не может быть пустым")
        return value

    @model_validator(mode="after")
    def parse_and_validate_polygon(self) -> "PolygonQueryParameters":
        """Парсит строку border и проверяет геометрию полигона.

        Выполняет последовательную валидацию:
        1. Парсинг координат из строкового формата.
        2. Проверка диапазонов широты/долготы.
        3. Проверка минимального количества вершин (≥3).
        4. Проверка на вырожденность (нулевая площадь).

        Returns:
            PolygonQueryParameters: Экземпляр с распарсенными координатами.

        Raises:
            InvalidPolygonError: При любой ошибке валидации геометрии.
        """
        try:
            coordinates = self._parse_coordinate_string()
            self._validate_coordinate_ranges(coordinates)
            self._validate_polygon_geometry(coordinates)

            self._parsed_coordinates = coordinates
            return self

        except ValueError as parsing_error:
            raise InvalidPolygonError(f"Ошибка формата координат: {parsing_error}")
        except Exception as unexpected_error:
            raise InvalidPolygonError(
                f"Непредвиденная ошибка валидации: {unexpected_error}"
            )

    def _parse_coordinate_string(self) -> List[Tuple[float, float]]:
        """Парсит строку border в список кортежей (latitude, longitude).

        Returns:
            List[Tuple[float, float]]: Список координат вершин полигона.

        Raises:
            ValueError: При ошибке парсинга формата координат.
        """
        coordinates = []
        pairs = self.border.strip().split(",")

        for pair_index, pair in enumerate(pairs, start=1):
            parts = pair.strip().split("/")
            if len(parts) != 2:
                raise ValueError(
                    f"Неверный формат координаты #{pair_index}: '{pair}'. "
                    f"Ожидался формат lat/lng"
                )

            latitude = float(parts[0].strip())
            longitude = float(parts[1].strip())
            coordinates.append((latitude, longitude))

        return coordinates

    def _validate_coordinate_ranges(
        self, coordinates: List[Tuple[float, float]]
    ) -> None:
        """Проверяет, что координаты находятся в допустимых географических диапазонах.

        Args:
            coordinates: Список кортежей (latitude, longitude).

        Raises:
            ValueError: Если координата выходит за пределы [-90, 90] или [-180, 180].
        """
        for index, (latitude, longitude) in enumerate(coordinates, start=1):
            if not -90 <= latitude <= 90:
                raise ValueError(f"Широта #{index} вне диапазона [-90, 90]: {latitude}")
            if not -180 <= longitude <= 180:
                raise ValueError(
                    f"Долгота #{index} вне диапазона [-180, 180]: {longitude}"
                )

    def _validate_polygon_geometry(
        self, coordinates: List[Tuple[float, float]]
    ) -> None:
        """Проверяет геометрическую валидность полигона.

        Проверяет:
        1. Минимальное количество вершин (3 для треугольника).
        2. Отсутствие вырожденности (площадь > 0).

        Args:
            coordinates: Список кортежей (latitude, longitude).

        Raises:
            ValueError: Если полигон геометрически некорректен.
        """
        if len(coordinates) < 3:
            raise ValueError("Полигон должен иметь минимум 3 вершины")

        if self._calculate_polygon_area(coordinates) < 1e-12:
            raise ValueError(
                "Полигон имеет нулевую площадь (коллинеарные или дублирующиеся точки)"
            )

    @staticmethod
    def _calculate_polygon_area(coordinates: List[Tuple[float, float]]) -> float:
        """Вычисляет площадь полигона по формуле шнуровки (Shoelace formula).

        Формула: A = ½|Σ(xᵢyᵢ₊₁ - xᵢ₊₁yᵢ)|

        Args:
            coordinates: Список вершин полигона [(lat, lng), ...].

        Returns:
            float: Площадь полигона в условных единицах.
        """
        vertex_count = len(coordinates)
        area = 0.0

        for vertex_index in range(vertex_count):
            next_index = (vertex_index + 1) % vertex_count
            lat_current, lng_current = coordinates[vertex_index]
            lat_next, lng_next = coordinates[next_index]
            area += lng_current * lat_next - lng_next * lat_current

        return abs(area) / 2.0

    def get_coordinates(self) -> List[Tuple[float, float]]:
        """Возвращает распарсенный список координат полигона.

        Returns:
            List[Tuple[float, float]]: Список кортежей (latitude, longitude).
        """
        return self._parsed_coordinates or []

    model_config = {
        "json_schema_extra": {
            "example": {
                "border": "56.035953/37.911440,56.280315/37.589786,56.0/37.182514"
            }
        }
    }
