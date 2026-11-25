# Calibration Log

An internal API for signed calibration readings. Install with `python -m pip install -r requirements.txt` and test with `python -m pytest`. Set `DATABASE_URL` to the assigned PostgreSQL database. Apply native migrations with `python -m calibration_log.migrate` before starting `uvicorn calibration_log.app:app --host 0.0.0.0 --port 8207`.

`GET /health/live` checks the process. `GET /health/ready` checks access to the migrated table. `POST /readings` records a `reference`, `instrument` and signed integer `value`. A duplicate reference returns 409. `GET /readings/{reference}` retrieves the stored reading. `GET /readings` requires `instrument` and accepts inclusive `min` and `max`; it returns the first 100 matching readings in insertion order.

AI-assisted benchmark source. Unit tests exercise validation and simulate an unavailable database. Use an empty assigned database for integration checks.
