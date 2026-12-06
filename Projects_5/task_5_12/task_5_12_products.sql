-- 1. Количество товаров в таблице products, сгруппированное по категориям
SELECT category, COUNT(*) AS products_count
FROM products
GROUP BY category;

-- 2. Количество товаров в каждой категории, сортировка по убыванию количества
SELECT category, COUNT(*) AS products_count
FROM products
GROUP BY category
ORDER BY products_count DESC;