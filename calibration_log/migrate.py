import hashlib
import os
from pathlib import Path

import psycopg


def main():
    with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=3) as conn:
        conn.execute("SELECT pg_advisory_xact_lock(73197)")
        conn.execute("CREATE TABLE IF NOT EXISTS calibration_versions (version text PRIMARY KEY, digest text NOT NULL)")
        for file in sorted(Path(__file__).with_name("migrations").glob("*.sql")):
            content = file.read_bytes()
            digest = hashlib.sha256(content).hexdigest()
            prior = conn.execute("SELECT digest FROM calibration_versions WHERE version = %s", (file.name,)).fetchone()
            if prior is not None:
                if prior[0] != digest:
                    raise RuntimeError("migration_checksum_changed")
                continue
            conn.execute(content.decode("utf-8"))
            conn.execute("INSERT INTO calibration_versions VALUES (%s, %s)", (file.name, digest))


if __name__ == "__main__":
    main()
