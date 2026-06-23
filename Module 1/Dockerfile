FROM python:3.13.11-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/
WORKDIR /nypipe
ENV PATH="/nypipe/.venv/bin/:$PATH"
COPY "pyproject.toml" "uv.lock" ".python-version" ./
RUN uv sync --locked
COPY "pipeline_cli.py" "pipeline_cli.py"
ENTRYPOINT ["python", "pipeline_cli.py"]
