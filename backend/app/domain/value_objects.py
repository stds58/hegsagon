"""Доменные Value Objects для модуля гексагонов.

Модуль содержит неизменяемые объекты-значения, инкапсулирующие
бизнес-правила и инварианты предметной области.
"""

from dataclasses import dataclass

import h3


@dataclass(frozen=True)
class H3Index:
    """Value Object для представления валидного H3-индекса.

    Гарантирует, что объект содержит только корректный H3-индекс,
    проверенный библиотекой h3. Индекс хранится в строковом формате.

    Attributes:
        value: Строковое представление H3-индекса (например, "8a11aa648367fff").
    """

    value: str

    def __post_init__(self) -> None:
        """Проверяет инвариант: значение должно быть валидным H3-индексом.

        Вызывается автоматически после создания экземпляра dataclass.

        Raises:
            TypeError: Если значение не является строкой.
            ValueError: Если строка не соответствует формату валидного H3-индекса.
        """
        if not isinstance(self.value, str):
            raise TypeError(
                f"H3Index должен быть строкой, получено {type(self.value).__name__}"
            )

        if not h3.is_valid_cell(self.value):
            raise ValueError(f"Невалидный H3-индекс: {self.value}")

    def __repr__(self) -> str:
        """Возвращает строковое представление для отладки.

        Returns:
            str: Форматированная строка с именем класса и значением.
        """
        return f"{self.__class__.__name__}('{self.value}')"

    def get_resolution(self) -> int:
        """Получает разрешение (уровень детализации) гексагона.

        Разрешение — целое число от 0 (крупные гексагоны) до 15 (мелкие).

        Returns:
            int: Значение разрешения от 0 до 15.
        """
        return h3.get_resolution(self.value)
