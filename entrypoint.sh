#!/bin/sh
# migrations run as a separate step (see the migrate service in docker-compose.yml)
exec /app/.venv/bin/fastapi run src/main.py --host 0.0.0.0 --port 8000