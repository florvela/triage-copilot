# Minimal runtime image for running the copilot in a restricted container.
# See docs/LOCAL_TESTING.md ("Sandboxing and secrets") for the hardened `docker run` flags.
FROM python:3.13-slim

# Run as a non-root user with no host privileges.
RUN useradd --create-home --uid 10001 appuser
WORKDIR /app

# Install dependencies first for layer caching.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Install the package (src/ layout) without bundling secrets: .env is never copied.
COPY pyproject.toml ./
COPY src ./src
COPY config ./config
COPY fixtures ./fixtures
RUN pip install --no-cache-dir --no-deps -e .

USER appuser
# Secrets are injected at run time via --env-file, not baked into the image.
CMD ["python", "-m", "app.config"]
