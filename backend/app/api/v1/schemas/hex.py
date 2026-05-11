"""Pydantic-схемы для валидации запросов к эндпоинту /hex.

Модуль содержит модели данных для парсинга и проверки входных параметров API.
"""

from pydantic import BaseModel, Field, field_validator

from backend.app.core.exceptions import InvalidH3IndexError


class HexQueryParameters(BaseModel):
    """Параметры запроса для получения гексагонов по родительскому индексу.

    Attributes:
        hex: Валидный H3-индекс в шестнадцатеричном строковом формате,
             например "8a11aa648367fff".
    """

    hex: str = Field(
        ...,
        description="H3-индекс гексагона в строковом формате",
        examples=["8a11aa648367fff"],
        min_length=15,
        max_length=17,
    )

    @field_validator("hex")
    @classmethod
    def validate_h3_format(cls, value: str) -> str:
        """Проверяет, что значение является валидным H3-индексом.

        Args:
            value: Строковое значение H3-индекса для проверки.

        Returns:
            str: Оригинальное значение, если проверка пройдена.

        Raises:
            InvalidH3IndexError: Если индекс пустой или не соответствует формату.
        """
        if not value:
            raise InvalidH3IndexError("H3-индекс не может быть пустым")

        if not value.isalnum():
            raise InvalidH3IndexError(
                f"Индекс должен содержать только шестнадцатеричные символы: {value}"
            )

        return value

    model_config = {"json_schema_extra": {"example": {"hex": "8a11aa648367fff"}}}
