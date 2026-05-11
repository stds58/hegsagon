FROM python:3.13-slim AS builder

ARG WORKDIR=/opt/heksagon

WORKDIR $WORKDIR

RUN pip install --no-cache-dir uv

COPY ../pyproject.toml .

RUN uv sync

FROM python:3.13-slim

ARG WORKDIR=/opt/heksagon
ARG USER=appuser
ARG UID=1000
ARG GID=1000

# Создаём непривилегированного пользователя без доступа к shell
# --no-create-home: не создаём домашнюю директорию (работаем в WORKDIR)
# --shell /sbin/nologin: запрещаем интерактивный вход для безопасности
RUN groupadd --gid ${GID} ${USER} \
    && useradd \
        --uid ${UID} \
        --gid ${GID} \
        --no-create-home \
        --shell /sbin/nologin \
        ${USER}

# Переменные окружения для Python и приложения
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=${WORKDIR} \
    WORKDIR=${WORKDIR} \
    PATH="${WORKDIR}/.venv/bin:$PATH"

WORKDIR $WORKDIR

# Устанавливаем curl для healthcheck (удаляем кэш пакетов после)
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder $WORKDIR/.venv $WORKDIR/.venv

# Копируем код приложения
COPY backend/ ${WORKDIR}/backend/

# Переключаемся на непривилегированного пользователя
USER ${UID}:${GID}

#CMD ["granian", "--interface", "asgi", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "backend.app.main:app"]
CMD ["granian", "--interface", "asgi", "--host", "0.0.0.0", "--port", "8000", "--reload", "backend.app.main:app"]
