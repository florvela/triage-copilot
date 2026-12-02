# syntax=docker/dockerfile:1
# Multi-stage build. The builder resolves and installs dependencies with uv (Rust-based,
# much faster than pip) into a self-contained venv; the runtime stage copies only that venv
# and the source, so the final image carries no build tooling. See docs/BUILD_CICD.md.

# ---- builder ---------------------------------------------------------------
FROM python:3.13-slim AS builder

# uv ships as a static binary; copy it from the official image at a pinned version.
COPY --from=ghcr.io/astral-sh/uv:0.5.11 /uv /bin/uv

ENV UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    VIRTUAL_ENV=/opt/venv
WORKDIR /app

# Install dependencies first for layer caching (only re-runs when requirements.txt changes).
COPY requirements.txt ./
RUN uv venv "$VIRTUAL_ENV" && uv pip install --no-cache -r requirements.txt

# Install the package itself (src/ layout) without re-resolving the already-installed deps.
COPY pyproject.toml ./
COPY src ./src
RUN uv pip install --no-cache --no-deps -e .

# ---- runtime ---------------------------------------------------------------
FROM python:3.13-slim AS runtime

# Run as a non-root user with no host privileges.
RUN useradd --create-home --uid 10001 appuser
ENV PATH="/opt/venv/bin:$PATH" \
    VIRTUAL_ENV=/opt/venv \
    PYTHONDONTWRITEBYTECODE=1
WORKDIR /app

# Copy only the resolved venv and the app sources from the builder — no uv, no caches.
COPY --from=builder /opt/venv /opt/venv
COPY --from=builder /app/src ./src
COPY pyproject.toml ./
COPY config ./config
COPY fixtures ./fixtures

USER appuser
# Secrets are injected at run time via --env-file, not baked into the image
# (see docs/LOCAL_TESTING.md for the hardened `docker run` flags).
CMD ["python", "-m", "app.config"]
