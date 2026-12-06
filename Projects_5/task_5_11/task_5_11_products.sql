-- 1. Все товары категории «Электроника»
SELECT * FROM products
WHERE category = 'Электроника';

-- 2. Товары категории «Одежда», в названии которых есть слово «женские»
SELECT * FROM products
WHERE category = 'Одежда'
  AND name LIKE '%женские%';

-- 3. Товары категорий «Продукты» или «Книги»
SELECT * FROM products
WHERE category = 'Продукты'
   OR category = 'Книги';

-- 4. Все товары, кроме категории «Бытовая техника»
SELECT * FROM products
WHERE category <> 'Бытовая техника';

-- 5. Товары из категорий «Электроника», «Одежда», «Книги»
SELECT * FROM products
WHERE category IN ('Электроника', 'Одежда', 'Книги');

-- 6. (Электроника + в названии «Samsung») ИЛИ (Бытовая техника)
SELECT * FROM products
WHERE (category = 'Электроника' AND name LIKE '%Samsung%')
   OR  category = 'Бытовая техника';

-- 7. (Категория из списка И id от 1 до 15 И без «Samsung» в названии)
--    ИЛИ категория «Книги»
SELECT * FROM products
WHERE (
        category IN ('Электроника', 'Одежда', 'Бытовая техника')
    AND id BETWEEN 1 AND 15
    AND name NOT LIKE '%Samsung%'
      )
   OR category = 'Книги';