"""Доменные сущности модуля гексагонов.

Модуль содержит бизнес-объекты, представляющие данные предметной области
с инкапсулированной логикой и инвариантами.
"""

from dataclasses import dataclass

from backend.app.domain.value_objects import H3Index


@dataclass(frozen=True)
class Hexagon:
    """Доменная сущность гексагона с метриками.

    Представляет гексагон системы индексации H3 с вычисленными
    бизнес-метриками level и cell_id.

    Attributes:
        h3_index: Value Object валидного H3-индекса.
        level: Вычисленная метрика уровня в диапазоне [-120, -47].
        cell_id: Вычисленный идентификатор ячейки в диапазоне [1, 100].
    """

    h3_index: H3Index
    level: int
    cell_id: int

    def __post_init__(self) -> None:
        """Проверяет инварианты сущности после инициализации.

        Validates:
            - level находится в допустимом диапазоне [-120, -47]
            - cell_id находится в допустимом диапазоне [1, 100]

        Raises:
            ValueError: Если метрики выходят за границы допустимых значений.
        """
        if not -120 <= self.level <= -47:
            raise ValueError(f"level вне диапазона [-120, -47]: {self.level}")
        if not 1 <= self.cell_id <= 100:
            raise ValueError(f"cell_id вне диапазона [1, 100]: {self.cell_id}")

    def to_list(self) -> list:
        """Конвертирует сущность в список для сериализации в ответе API.

        Returns:
            list: Список [h3_index: str, level: int, cell_id: int].
        """
        return [self.h3_index.value, self.level, self.cell_id]
