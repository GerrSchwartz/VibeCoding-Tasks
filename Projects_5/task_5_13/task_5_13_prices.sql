UPDATE prices
SET price = ROUND(price * 1.10, 2)
WHERE price < 1000;