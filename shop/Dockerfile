# Built from the repository's top folder, which holds the locked list of packages.
FROM python:3.13-slim-trixie@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f

COPY --from=ghcr.io/astral-sh/uv:0.11.1@sha256:fc93e9ecd7218e9ec8fba117af89348eef8fd2463c50c13347478769aaedd0ce /uv /bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-cache --no-python-downloads
COPY shop/*.py shop/

# An ordinary user, not root. A new Docker volume at /switches takes over this folder's owner.
RUN useradd --uid 1000 shop && mkdir /switches && chown shop /switches
USER shop
ENV PATH="/app/.venv/bin:$PATH" SWITCH_FILE=/switches/switches.json
CMD ["uvicorn", "--factory", "shop.orders:app", "--host", "0.0.0.0", "--port", "8000"]
