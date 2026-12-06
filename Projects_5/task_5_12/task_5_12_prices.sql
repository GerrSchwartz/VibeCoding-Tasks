-- 1. Количество записей о ценах для каждого товара
SELECT product_id, COUNT(*) AS prices_count
FROM prices
GROUP BY product_id
ORDER BY product_id;

-- 2. Средняя цена для каждого товара
SELECT product_id, AVG(price) AS avg_price
FROM prices
GROUP BY product_id
ORDER BY product_id;

-- 3. Минимальная цена для каждого товара
SELECT product_id, MIN(price) AS min_price
FROM prices
GROUP BY product_id
ORDER BY product_id;

-- 4. Максимальная цена для каждого товара
SELECT product_id, MAX(price) AS max_price
FROM prices
GROUP BY product_id
ORDER BY product_id;