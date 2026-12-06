-- 1. Сначала создаём таблицу products, т.к. на неё ссылаются внешние ключи
CREATE TABLE products (
    id       SERIAL PRIMARY KEY,
    name     VARCHAR(100) NOT NULL,
    category VARCHAR(50)
);

-- 2. Таблица цен (один товар — много цен)
CREATE TABLE prices (
    id         SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES products(id),
    price      NUMERIC(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Таблица поставщиков (один товар — несколько поставщиков)
CREATE TABLE suppliers (
    id         SERIAL PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    product_id INTEGER REFERENCES products(id)
);