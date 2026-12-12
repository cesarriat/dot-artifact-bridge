FROM python:3.12-slim
WORKDIR /opt/bridge
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir '.[hosted]' && useradd --create-home bridge
USER bridge
EXPOSE 8080
CMD ["python","-m","uvicorn","dot_artifact_bridge.workspaces:factory","--factory","--host","0.0.0.0","--port","8080","--no-access-log","--no-proxy-headers"]
