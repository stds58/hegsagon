"""Конфигурация приложения.

Модуль предоставляет централизованное управление настройками
через pydantic-settings с поддержкой переменных окружения
и файлов секретов.
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings


def _read_secret_file(file_path: str) -> str:
    """Читает содержимое файла секрета.

    Функция предназначена для безопасной загрузки чувствительных
    данных (ключи, пароли) из файлов, монтируемых в контейнер.

    Args:
        file_path: Абсолютный путь к файлу с секретом.

    Returns:
        str: Содержимое файла без ведущих/замыкающих пробелов.

    Raises:
        RuntimeError: Если файл не найден по указанному пути.
    """
    if not file_path:
        return ""

    try:
        with Path(file_path).open("r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError as error:
        raise RuntimeError(f"Secret file not found: {file_path}") from error


class ApplicationSettings(BaseSettings):
    """Настройки приложения, загружаемые из окружения и файлов.

    Attributes:
        debug_mode: Флаг режима отладки (включает подробные логи).
        session_secret_key_file: Путь к файлу с ключом для сессионного middleware.
        granian_workers: Количество воркеров Granian для обработки запросов.
    """

    # app
    DEBUG_MODE: bool
    SESSION_MIDDLEWARE_SECRET_KEY_FILE: str = ""
    GRANIAN_WORKERS: int

    @property
    def SESSION_MIDDLEWARE_SECRET_KEY(self) -> str:  # pylint: disable=invalid-name
        """Возвращает ключ для middleware сессий, прочитанный из файла.

        Returns:
            str: Ключ для middleware сессий.
        """
        return _read_secret_file(self.SESSION_MIDDLEWARE_SECRET_KEY_FILE)

    # model_config = ConfigDict(
    #     env_file=".env",
    #     env_file_encoding="utf-8",
    #     extra="ignore",
    # )


@lru_cache(maxsize=1)
def get_settings() -> ApplicationSettings:
    """Получает кешированный экземпляр настроек приложения.

    Кэширование предотвращает повторное чтение файлов и парсинг
    переменных окружения при каждом импорте модуля.

    Returns:
        ApplicationSettings: Единственный экземпляр настроек.
    """
    return ApplicationSettings()


# Глобальный экземпляр для импорта в других модулях
settings = get_settings()
