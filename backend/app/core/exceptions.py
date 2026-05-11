"""Пользовательские исключения домена приложения.

Модуль содержит иерархию исключений для обработки ошибок
бизнес-логики с понятными сообщениями и кодами статусов.
"""

from fastapi import HTTPException, status


class DomainException(HTTPException):
    """Базовый класс для исключений доменной логики.

    Наследуется от HTTPException для автоматической интеграции
    с обработкой ошибок FastAPI.
    """

    def __init__(
        self, detail: str, status_code: int = status.HTTP_400_BAD_REQUEST
    ) -> None:
        """Инициализирует исключение с сообщением и статусом.

        Args:
            detail: Человекочитаемое описание ошибки.
            status_code: HTTP-код статуса ответа.
        """
        super().__init__(status_code=status_code, detail=detail)


class InvalidH3IndexError(DomainException):
    """Исключение для невалидных H3-индексов.

    Возникает при передаче индекса, не соответствующего формату
    библиотеки H3 или не проходящего доменную валидацию.
    """

    def __init__(self, detail: str) -> None:
        """Инициализирует исключение с кодом 422 (Unprocessable Entity).

        Args:
            detail: Описание причины невалидности индекса.
        """
        super().__init__(
            detail=detail, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY
        )


class InvalidResolutionError(DomainException):
    """Исключение для некорректного разрешения агрегации.

    Возникает при передаче значения resolution вне допустимого диапазона.
    """

    def __init__(self, detail: str) -> None:
        """Инициализирует исключение с кодом 422.

        Args:
            detail: Описание ошибки валидации разрешения.
        """
        super().__init__(
            detail=detail, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY
        )


class InvalidPolygonError(DomainException):
    """Исключение для некорректных геометрических полигонов.

    Возникает при передаче полигона с недостаточным количеством
    вершин, вырожденной площадью или неверным форматом координат.
    """

    def __init__(self, detail: str) -> None:
        """Инициализирует исключение с кодом 422.

        Args:
            detail: Описание геометрической ошибки.
        """
        super().__init__(
            detail=detail, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY
        )
