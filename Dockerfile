# Dependencies are installed on the build computer's own architecture, because it
# may not be able to run 32-bit ARM programs. That is safe only for pure Python,
# so the one optional compiled file (a MarkupSafe speed-up) is removed, and the
# build stops if any other dependency brings compiled code.
# Bookworm on purpose: newer Debian images can fail on older 32-bit Pi systems.
FROM --platform=$BUILDPLATFORM python:3.13-slim-bookworm AS dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --target /deps -r requirements.txt \
  && rm -f /deps/markupsafe/_speedups*.so \
  && test -z "$(find /deps -name '*.so*')"

FROM python:3.13-slim-bookworm
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/deps \
    DATA_DIR=/data GOALS_FILE=/app/goals.json
WORKDIR /app
COPY --from=dependencies /deps /deps
COPY src/ src/
COPY goals.json .
USER 1000:1000
EXPOSE 3650
HEALTHCHECK --interval=5m --timeout=20s --start-period=60s \
  CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:3650/healthz', timeout=10)"]
# Keep one worker: the lock that protects the CSV files works within one process.
CMD ["python", "-m", "gunicorn", "--chdir", "src", "--bind", "0.0.0.0:3650", "--workers", "1", "--threads", "4", "--no-control-socket", "app:create_app()"]
