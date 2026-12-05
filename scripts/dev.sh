#!/usr/bin/env bash
# Menjalankan backend (port 8000) dan frontend (port 5173) sekaligus.
set -e
cd "$(dirname "$0")/.."
trap 'kill 0' EXIT
(cd backend && uvicorn main:app --host 0.0.0.0 --port 8000) &
cd frontend && npm run dev
