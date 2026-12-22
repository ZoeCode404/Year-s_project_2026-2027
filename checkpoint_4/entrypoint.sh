#!/bin/bash
set -e

echo "Alembic создает таблицы"
alembic upgrade head

echo "Запуск Uvicorn"
exec uvicorn app.main:app --host 0.0.0.0 --port 8000