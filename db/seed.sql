TRUNCATE TABLE products;

INSERT INTO products (name, category, price, created_at, updated_at)
SELECT
    'Product ' || gs AS name,
    (ARRAY[
        'books',
        'clothing',
        'electronics',
        'fitness',
        'home',
        'kitchen',
        'outdoors',
        'toys'
    ])[1 + (gs % 8)] AS category,
    round((5 + random() * 995)::numeric, 2) AS price,
    now() - (gs || ' seconds')::interval AS created_at,
    now() - ((gs % 86400) || ' seconds')::interval AS updated_at
FROM generate_series(1, 200000) AS gs;

ANALYZE products;
