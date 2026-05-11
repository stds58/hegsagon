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

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=${WORKDIR} \
    WORKDIR=${WORKDIR} \
    PATH="${WORKDIR}/.venv/bin:$PATH"

WORKDIR $WORKDIR

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid ${GID} appuser \
    && useradd --uid ${UID} --gid ${GID} --no-create-home --shell /usr/sbin/nologin appuser \
    && mkdir -p /tmp /run \
    && chmod 1777 /tmp \
    && chmod 755 /run

COPY --from=builder --chown=${UID}:${GID} $WORKDIR/.venv $WORKDIR/.venv

COPY --chown=${UID}:${GID} backend/ ${WORKDIR}/backend/

RUN rm -f /bin/bash /bin/sh /bin/dash /usr/bin/sh /usr/bin/dash

USER ${UID}:${GID}

ENTRYPOINT ["granian"]
CMD []
