FROM python:3.12-slim AS build
WORKDIR /build
COPY requirements.txt .
RUN pip wheel --wheel-dir /wheels -r requirements.txt
FROM python:3.12-slim
WORKDIR /app
COPY --from=build /wheels /wheels
RUN pip install --no-index /wheels/* && rm -rf /wheels && useradd --create-home app
COPY taxi taxi
COPY sql sql
COPY tests tests
USER app
ENV PYTHONUNBUFFERED=1
ENTRYPOINT ["python", "-m", "taxi.pipeline"]
