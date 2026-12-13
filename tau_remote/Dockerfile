FROM python:3.13-alpine
ARG BUILD_VERSION=0.1.0
LABEL org.opencontainers.image.source="https://github.com/firebreakHD/TRC-AI" \
      org.opencontainers.image.title="TAU Remote" \
      org.opencontainers.image.version="$BUILD_VERSION"
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY tau_remote/app.py /app/app.py
COPY tau_remote/static/ /app/static/
EXPOSE 8099
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=30s --timeout=4s --start-period=5s \
  CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8099/healthz', timeout=2).close()"
CMD ["python3", "/app/app.py"]
