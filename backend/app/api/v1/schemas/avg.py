"""Pydantic-схемы для валидации запросов к эндпоинту /avg.

Модуль содержит модели для параметров агрегации гексагонов по разрешению.
"""

from pydantic import BaseModel, Field, field_validator


class AggregationQueryParameters(BaseModel):
    """Параметры запроса для агрегации метрик гексагонов.

    Attributes:
        resolution: Целевое разрешение H3 для группировки (0–12).
    """

    resolution: int = Field(
        ...,
        description="Разрешение H3 для агрегации (диапазон 0–12)",
        ge=0,
        le=12,
        examples=[0, 5, 12],
    )

    @field_validator("resolution")
    @classmethod
    def validate_resolution_type(cls, value: int) -> int:
        """Проверяет, что разрешение является целым числом.

        Валидация типа делегирована Pydantic через аннотацию `int`.
        Метод резервирует место для будущей сложной логики.

        Args:
            value: Значение разрешения для проверки.

        Returns:
            int: Проверенное значение разрешения.
        """
        return value

    model_config = {"json_schema_extra": {"example": {"resolution": 0}}}
