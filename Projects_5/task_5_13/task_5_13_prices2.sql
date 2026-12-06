UPDATE prices
SET price = ROUND(price * 1.05, 2)
WHERE product_id <= 5
  AND price < 10000;