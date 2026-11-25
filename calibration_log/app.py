import os
from typing import Annotated

import psycopg
from fastapi import FastAPI, HTTPException, Path, Query
from psycopg.rows import dict_row
from pydantic import BaseModel, ConfigDict, Field, StrictInt

IDENTIFIER = r"^[A-Za-z0-9][A-Za-z0-9-]*$"
LIMIT = 1_000_000
SELECT_READING = "SELECT reference, instrument, value FROM calibration_readings"


class Reading(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reference: str = Field(min_length=1, max_length=48, pattern=IDENTIFIER)
    instrument: str = Field(min_length=1, max_length=40, pattern=IDENTIFIER)
    value: StrictInt = Field(ge=-LIMIT, le=LIMIT)


def db():
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=3, row_factory=dict_row)


app = FastAPI(title="Calibration Log")


@app.exception_handler(psycopg.Error)
@app.exception_handler(KeyError)
async def database_unavailable(_request, _error):
    from fastapi.responses import JSONResponse

    return JSONResponse({"detail": "database_unavailable"}, status_code=503)


@app.get("/health/live")
def live():
    return {"status": "ok"}


@app.get("/health/ready")
def ready():
    with db() as conn:
        conn.execute("SELECT id FROM calibration_readings LIMIT 1")
    return {"status": "ready"}


@app.post("/readings", status_code=201)
def create(reading: Reading):
    try:
        with db() as conn:
            return conn.execute(
                "INSERT INTO calibration_readings (reference, instrument, value) VALUES (%s, %s, %s) "
                "RETURNING reference, instrument, value",
                (reading.reference, reading.instrument, reading.value),
            ).fetchone()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(409, "duplicate_reference") from None


@app.get("/readings/{reference}")
def get(reference: Annotated[str, Path(max_length=48, pattern=IDENTIFIER)]):
    with db() as conn:
        reading = conn.execute(SELECT_READING + " WHERE reference = %s", (reference,)).fetchone()
    if reading is None:
        raise HTTPException(404, "reading_not_found")
    return reading


@app.get("/readings")
def listing(
    instrument: Annotated[str, Query(max_length=40, pattern=IDENTIFIER)],
    minimum: Annotated[int, Query(alias="min", ge=-LIMIT, le=LIMIT)] = -LIMIT,
    maximum: Annotated[int, Query(alias="max", ge=-LIMIT, le=LIMIT)] = LIMIT,
):
    if minimum > maximum:
        raise HTTPException(400, "reversed_range")
    with db() as conn:
        readings = conn.execute(
            SELECT_READING + " WHERE instrument = %s AND value BETWEEN %s AND %s ORDER BY id LIMIT 100",
            (instrument, minimum, maximum),
        ).fetchall()
    return {"readings": readings}
