import psycopg2
import pandas as pd

# ---------- 1. Подключение ----------
conn = psycopg2.connect(
    host="localhost",
    port=5435,
    dbname="student_task",       # <-- имя вашей БД
    user="postgres",
    password="student",
    client_encoding="UTF8", # важно для кириллицы
)
conn.set_client_encoding("UTF8")

# Проверка соединения
with conn.cursor() as cur:
    cur.execute("SELECT version();")
    print("Подключено к:", cur.fetchone()[0])
print("Кодировка клиента:", conn.encoding)
print("=" * 70)

try:
    # ---------- 2. JOIN prices + products ----------
    sql = """
        SELECT pr.id           AS price_id,
               p.name          AS product_name,
               p.category      AS category,
               pr.price        AS price,
               pr.created_at   AS created_at
        FROM prices pr
        JOIN products p ON p.id = pr.product_id
        ORDER BY p.name, pr.created_at;
    """
    df = pd.read_sql_query(sql, conn)
    print("Строк в выборке:", len(df))
    print(df.head())
    print("=" * 70)

    # ---------- 3. Описательные статистики по price ----------
    print("СТАТИСТИКА ПО ЦЕНАМ (руб.):")
    print(f"  Среднее значение       : {df['price'].mean():>10,.2f} руб.")
    print(f"  Медиана                : {df['price'].median():>10,.2f} руб.")
    print(f"  Стандартное отклонение : {df['price'].std():>10,.2f} руб.")
    print(f"  Минимум                : {df['price'].min():>10,.2f} руб.")
    print(f"  Максимум               : {df['price'].max():>10,.2f} руб.")
    print("=" * 70)

    # ---------- 4. Квартили и IQR, товары дороже Q3 ----------
    q1 = df["price"].quantile(0.25)
    q2 = df["price"].quantile(0.50)  # = медиана
    q3 = df["price"].quantile(0.75)
    iqr = q3 - q1

    print("КВАРТИЛИ (руб.):")
    print(f"  Q1  = {q1:,.2f}")
    print(f"  Q2  = {q2:,.2f}  (медиана)")
    print(f"  Q3  = {q3:,.2f}")
    print(f"  IQR = {iqr:,.2f}")
    print()

    above_q3 = (
        df[df["price"] > q3]
        .loc[:, ["product_name", "category", "price"]]
        .sort_values("price", ascending=False)
        .reset_index(drop=True)
    )
    print(f"Товары дороже Q3 ({len(above_q3)} шт.):")
    print(above_q3.to_string(index=False))
    print("=" * 70)

    # ---------- 5. Агрегация по категориям ----------
    by_cat = (
        df.groupby("category")["price"]
          .agg(
              кол_цен="count",
              средняя="mean",
              медиана="median",
              станд_откл="std",
          )
          .sort_values("средняя", ascending=False)
          .round(2)
    )
    print("СТАТИСТИКА ПО КАТЕГОРИЯМ (руб.):")
    print(by_cat.to_string())
    print("=" * 70)

    # ---------- 6. Разброс цен по товарам, топ-5 ----------
    spread = (
        df.groupby(["product_name", "category"])["price"]
          .agg(мин_цена="min", макс_цена="max")
          .reset_index()
    )
    spread["разброс"] = spread["макс_цена"] - spread["мин_цена"]
    top5 = (
        spread.sort_values("разброс", ascending=False)
              .head(5)
              .reset_index(drop=True)
    )
    print("ТОП-5 ТОВАРОВ С НАИБОЛЬШИМ РАЗБРОСОМ ЦЕН (руб.):")
    print(top5.to_string(index=False))

finally:
    conn.close()
    print("\nСоединение закрыто.")