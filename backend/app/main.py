"""Точка входа в приложение FastAPI.

Модуль инициализирует экземпляр приложения, подключает middleware,
маршруты и настраивает параметры запуска для локальной разработки.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.v1.router import api_router as v1_api_router
from backend.app.core.config import settings


def create_application() -> FastAPI:
    """Создаёт и настраивает экземпляр приложения FastAPI.

    Returns:
        FastAPI: Настроенный экземпляр приложения с middleware и маршрутами.
    """
    app = FastAPI(
        debug=settings.DEBUG_MODE,
        # lifespan=application_lifespan,
        title="Heksagon API",
        description="API для работы с геоданными на базе системы гексагональной индексации H3",
        version="0.1.0",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
    )

    _configure_cors_middleware(app)
    _register_api_routes(app)

    return app


def _configure_cors_middleware(app: FastAPI) -> None:
    """Настраивает middleware для обработки CORS-запросов.

    Разрешает запросы с любых источников с отключённой передачей учётных данных.
    Конфигурация соответствует требованиям тестового задания.

    Args:
        app: Экземпляр приложения для регистрации middleware.
    """
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )


def _register_api_routes(app: FastAPI) -> None:
    """Регистрирует маршруты API версии 1 в приложении.

    Args:
        app: Экземпляр приложения для подключения роутеров.
    """
    app.include_router(v1_api_router)


# Экземпляр приложения для импорта в ASGI-серверах
app = create_application()


if __name__ == "__main__":
    import os
    import subprocess
    import sys

    def run_development_server() -> None:
        """Запускает приложение в режиме разработки с Granian и авто-перезагрузкой.

        Использует subprocess для запуска Granian с параметрами,
        подходящими для локальной разработки.
        """
        command = [
            "granian",
            "--interface",
            "asgi",
            "--host",
            "127.0.0.1",
            "--port",
            "8000",
            "--workers",
            str(settings.granian_workers),
            "--reload",
            "--access-log",
            "--access-log-fmt",
            '[%(time)s] %(addr)s - "%(method)s %(path)s" %(status)d',
            "backend.app.main:app",
        ]

        try:
            environment = os.environ.copy()
            environment["PYTHONUNBUFFERED"] = "1"
            subprocess.run(command, check=True, env=environment)
        except KeyboardInterrupt:
            print("\nСервер остановлен пользователем.")
        except subprocess.CalledProcessError as error:
            print(f"Ошибка запуска Granian: {error}", file=sys.stderr)
            sys.exit(1)
        except FileNotFoundError:
            print(
                "Ошибка: granian не найден. "
                "Убедитесь, что виртуальное окружение активировано и зависимости установлены.",
                file=sys.stderr,
            )
            sys.exit(1)

    run_development_server()
