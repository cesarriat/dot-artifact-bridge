FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml .
COPY src ./src
RUN pip install --no-cache-dir . && useradd -m bridge && mkdir /data && chown bridge /data
USER bridge
ENV BRIDGE_V03_DB=/data/bridge.sqlite3
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "dot_artifact_bridge.service:app", "--host", "0.0.0.0", "--port", "8000"]
