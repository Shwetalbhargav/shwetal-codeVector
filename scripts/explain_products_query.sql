EXPLAIN ANALYZE
SELECT id, name, category, price, created_at, updated_at
FROM products
WHERE category = 'electronics'
ORDER BY created_at DESC, id DESC
LIMIT 50;

EXPLAIN ANALYZE
SELECT id, name, category, price, created_at, updated_at
FROM products
WHERE category = 'electronics'
  AND (created_at, id) <= (
    SELECT created_at, id
    FROM products
    WHERE category = 'electronics'
    ORDER BY created_at DESC, id DESC
    LIMIT 1
  )
ORDER BY created_at DESC, id DESC
LIMIT 50;
