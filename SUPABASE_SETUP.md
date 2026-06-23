# Supabase Setup

Use Supabase as the hosted PostgreSQL database.

## 1. Create The Project

1. Go to Supabase and create a new project.
2. Save the database password.
3. In the project dashboard, click **Connect**.

## 2. Pick The Right Connection String

Recommended for this assignment:

```text
Session Pooler
```

It usually looks like:

```text
postgresql://postgres.PROJECT_REF:YOUR_PASSWORD@aws-0-REGION.pooler.supabase.com:5432/postgres?sslmode=require
```

Why Session Pooler:

- It works well from IPv4-only networks.
- It is suitable for app servers like Render.
- It is also a good choice for setup/seed scripts.

The app also disables psycopg prepared statements, so it can work with Supabase's Transaction Pooler if needed. Still, Session Pooler is the simpler choice here.

## 3. Configure Local `.env`

Copy `.env.example`:

```powershell
copy .env.example .env
```

Then set:

```text
DATABASE_URL=postgresql://postgres.PROJECT_REF:YOUR_PASSWORD@aws-0-REGION.pooler.supabase.com:5432/postgres?sslmode=require
```

If your password has special characters like `@`, `#`, `/`, or `:`, URL-encode it before pasting it into the connection string.

## 4. Create Tables And Seed Data

```powershell
.\.venv\Scripts\python.exe scripts/init_db.py
.\.venv\Scripts\python.exe scripts/seed_db.py
```

The seed script inserts all 200,000 rows using one set-based SQL statement, so it should be much faster than a Python loop.

## 5. Run The App

```powershell
.\.venv\Scripts\uvicorn.exe app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000
```

## 6. Render Environment Variable

In Render, add:

```text
DATABASE_URL=postgresql://postgres.PROJECT_REF:YOUR_PASSWORD@aws-0-REGION.pooler.supabase.com:5432/postgres?sslmode=require
```

Then deploy with:

```text
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```
