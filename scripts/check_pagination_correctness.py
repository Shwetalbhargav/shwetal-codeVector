from datetime import UTC, datetime
from pathlib import Path
import sys

import psycopg
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.config import settings
from app.main import app


def insert_newer_products(count: int = 50) -> None:
    with psycopg.connect(settings.database_url, prepare_threshold=None) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO products (name, category, price, created_at, updated_at)
                SELECT
                    'Concurrent Product ' || gs,
                    'electronics',
                    99.99,
                    %(now)s + (gs || ' milliseconds')::interval,
                    %(now)s + (gs || ' milliseconds')::interval
                FROM generate_series(1, %(count)s) AS gs
                """,
                {"now": datetime.now(UTC), "count": count},
            )


if __name__ == "__main__":
    with TestClient(app) as client:
        first = client.get("/products", params={"limit": 50, "category": "electronics"})
        first.raise_for_status()
        page_one = first.json()

        insert_newer_products()

        second = client.get(
            "/products",
            params={
                "limit": 50,
                "category": "electronics",
                "cursor": page_one["next_cursor"],
            },
        )
        second.raise_for_status()
        page_two = second.json()

    page_one_ids = {item["id"] for item in page_one["items"]}
    page_two_ids = {item["id"] for item in page_two["items"]}
    overlap = page_one_ids & page_two_ids

    assert not overlap, f"Duplicate products across pages: {overlap}"
    assert len(page_two["items"]) == 50
    print("Pagination correctness check passed: no duplicate rows after concurrent inserts.")
