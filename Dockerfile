FROM python:3.12-slim

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

WORKDIR /app

# Copy dependency files first for layer caching
COPY pyproject.toml uv.lock* ./

# Install dependencies
RUN uv sync --frozen --no-dev

# Copy project
COPY . .

# Make entrypoint executable
RUN chmod +x entrypoint.sh
ENV PATH="/app/.venv/bin:$PATH"

RUN chmod +x entrypoint.sh
CMD ["sh", "entrypoint.sh"]
