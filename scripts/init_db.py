from pathlib import Path

import psycopg

from app.config import settings


ROOT = Path(__file__).resolve().parents[1]


def run_sql(path: Path) -> None:
    sql = path.read_text(encoding="utf-8")
    with psycopg.connect(settings.database_url, prepare_threshold=None) as conn:
        with conn.cursor() as cur:
            cur.execute(sql)


if __name__ == "__main__":
    run_sql(ROOT / "db" / "schema.sql")
    print("Schema is ready.")
