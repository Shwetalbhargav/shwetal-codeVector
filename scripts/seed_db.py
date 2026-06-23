from pathlib import Path
import sys

import psycopg


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.config import settings


if __name__ == "__main__":
    sql = (ROOT / "db" / "seed.sql").read_text(encoding="utf-8")
    with psycopg.connect(settings.database_url, prepare_threshold=None) as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            count = cur.execute("SELECT count(*) AS total FROM products").fetchone()[0]
    print(f"Seeded {count:,} products.")
