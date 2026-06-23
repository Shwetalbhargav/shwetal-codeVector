# CodeVector Product Browser

Small FastAPI + PostgreSQL backend for browsing 200,000 products newest first with category filtering and fast, stable cursor pagination.

## Why This Approach

The API uses keyset pagination over `(created_at DESC, id DESC)` instead of `OFFSET`.

On the first page request, the server captures a snapshot anchor: the newest visible product for the selected category. Every later page is constrained to rows at or below that anchor, and then advances using the last row from the previous page.

That means if 50 newer products are inserted while someone is browsing, the current browsing session keeps a stable view. The user will not see duplicates and will not miss rows inside that original snapshot.

## API

```http
GET /products?limit=50
GET /products?category=electronics&limit=50
GET /products?category=electronics&limit=50&cursor=...
GET /categories
GET /health
```

Example response:

```json
{
  "items": [
    {
      "id": "5dbff9be-c7b8-4bc7-91c8-0603a74b8a34",
      "name": "Product 1",
      "category": "electronics",
      "price": "49.99",
      "created_at": "2026-06-23T09:00:00Z",
      "updated_at": "2026-06-23T09:00:00Z"
    }
  ],
  "next_cursor": "..."
}
```

## Local Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
copy .env.example .env
docker compose up -d
python scripts/init_db.py
python scripts/seed_db.py
uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000
```

## Correctness Check

After seeding and starting Postgres:

```bash
python scripts/check_pagination_correctness.py
```

The script fetches page 1, inserts 50 newer products, fetches page 2 using the original cursor, and asserts there are no duplicate products across pages.

Fast local checks that do not need Postgres:

```bash
pytest
```

## Database

Products table:

```sql
CREATE TABLE products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    price NUMERIC(10, 2) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL
);
```

Indexes:

```sql
CREATE INDEX idx_products_newest
    ON products (created_at DESC, id DESC);

CREATE INDEX idx_products_category_newest
    ON products (category, created_at DESC, id DESC);
```

## Deployment

Recommended free setup:

- Backend: Render web service
- Database: Supabase PostgreSQL

Supabase-specific setup is in [SUPABASE_SETUP.md](SUPABASE_SETUP.md).

Render start command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Environment variable:

```text
DATABASE_URL=postgresql://postgres.PROJECT_REF:YOUR_PASSWORD@aws-0-REGION.pooler.supabase.com:5432/postgres?sslmode=require
```

Run these once against the hosted database:

```bash
python scripts/init_db.py
python scripts/seed_db.py
```

Optional query-plan check:

```bash
psql "$DATABASE_URL" -f scripts/explain_products_query.sql
```

## What I Would Improve With More Time

- Add signed cursors so clients cannot alter cursor payloads.
- Add integration tests running against a disposable Postgres container.
- Add API rate limits and structured request logging.
- Add total category counts using cached/materialized stats if the product catalog needs dashboards.

## How I Used AI

I used AI to speed up scaffolding, compare pagination strategies, and create the bonus UI. I kept the core pagination design small enough to explain and change live: keyset pagination with a snapshot anchor over `(created_at, id)`.
