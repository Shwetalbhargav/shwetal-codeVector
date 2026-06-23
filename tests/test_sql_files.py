from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_schema_has_keyset_indexes():
    schema = (ROOT / "db" / "schema.sql").read_text(encoding="utf-8")

    assert "(created_at DESC, id DESC)" in schema
    assert "(category, created_at DESC, id DESC)" in schema


def test_seed_uses_set_based_insert_for_200k_rows():
    seed = (ROOT / "db" / "seed.sql").read_text(encoding="utf-8")

    assert "generate_series(1, 200000)" in seed
    assert "INSERT INTO products" in seed
