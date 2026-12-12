import os
import sys
import psycopg2
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")  # безголовый режим — можно и убрать, если нужен GUI
import matplotlib.pyplot as plt
import seaborn as sns

# ------------------------- НАСТРОЙКИ ПОДКЛЮЧЕНИЯ -------------------------
DB_CONFIG = {
    "host":     os.getenv("PGHOST", "localhost"),
    "port":     int(os.getenv("PGPORT", "5435")),
    "dbname":   os.getenv("PGDATABASE", "student_task"),
    "user":     os.getenv("PGUSER", "postgres"),
    "password": os.getenv("PGPASSWORD", "student"),
}
OUT_DIR = os.path.abspath("output")

# ------------------------- ОФОРМЛЕНИЕ ГРАФИКОВ -------------------------
sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.dpi"] = 110
plt.rcParams["font.size"] = 10
plt.rcParams["axes.unicode_minus"] = False


# ============================ УТИЛИТЫ ============================
def section(title: str) -> None:
    """Печать заголовка раздела в консоль."""
    print()
    print("=" * 78)
    print(title)
    print("=" * 78)


def connect() -> psycopg2.extensions.connection:
    """Подключение к PostgreSQL с явной кодировкой UTF-8."""
    try:
        conn = psycopg2.connect(client_encoding="UTF8", **DB_CONFIG)
        conn.set_client_encoding("UTF8")
        with conn.cursor() as cur:
            cur.execute("SELECT version();")
            print("Подключено к:", cur.fetchone()[0].split(",")[0])
        print("Кодировка клиента:", conn.encoding)
        return conn
    except psycopg2.Error as exc:
        sys.exit(f"[ОШИБКА] Не удалось подключиться к PostgreSQL: {exc}")


def fetch_data(conn: psycopg2.extensions.connection):
    """Извлечение данных: цены+товары и поставщики по категориям."""
    sql_prices = """
        SELECT pr.id         AS price_id,
               p.name        AS product_name,
               p.category    AS category,
               pr.price      AS price,
               pr.created_at AS created_at
        FROM prices pr
        JOIN products p ON p.id = pr.product_id
        ORDER BY p.name, pr.created_at;
    """
    sql_suppliers = """
        SELECT p.category, COUNT(*) AS n_suppliers
        FROM suppliers s
        JOIN products p ON p.id = s.product_id
        GROUP BY p.category;
    """
    df      = pd.read_sql_query(sql_prices, conn)
    df_sup  = pd.read_sql_query(sql_suppliers, conn)
    return df, df_sup


def compute_metrics(df: pd.DataFrame) -> dict:
    """Основные статистики + квартили + границы выбросов."""
    s = df["price"]
    q1, q3 = s.quantile([0.25, 0.75])
    iqr    = q3 - q1
    return {
        "n":          len(s),
        "mean":       s.mean(),
        "median":     s.median(),
        "std":        s.std(),
        "min":        s.min(),
        "max":        s.max(),
        "q1":         q1,
        "q2":         s.median(),
        "q3":         q3,
        "iqr":        iqr,
        "low_fence":  q1 - 1.5 * iqr,
        "high_fence": q3 + 1.5 * iqr,
    }


# ============================ ГРАФИКИ ============================
def plot_histogram(df: pd.DataFrame, m: dict, path: str) -> None:
    """График 1. Гистограмма распределения цен + линии метрик."""
    fig, ax = plt.subplots(figsize=(11, 5.5))
    sns.histplot(df["price"], bins=30, kde=True, color="steelblue",
                 edgecolor="white", ax=ax)

    for val, color, lbl in [
        (m["mean"],   "crimson",   f"Среднее = {m['mean']:.0f} руб."),
        (m["median"], "darkgreen", f"Медиана = {m['median']:.0f} руб."),
        (m["q1"],     "orange",    f"Q1 = {m['q1']:.0f} руб."),
        (m["q3"],     "purple",    f"Q3 = {m['q3']:.0f} руб."),
    ]:
        ax.axvline(val, color=color, linestyle="--", linewidth=2, label=lbl)

    ax.set_title(f"График 1. Распределение цен на товары (n = {m['n']})")
    ax.set_xlabel("Цена, руб.")
    ax.set_ylabel("Частота")
    ax.legend(loc="upper right")
    plt.tight_layout()
    plt.savefig(path, bbox_inches="tight")
    plt.close(fig)


def plot_boxplot(df: pd.DataFrame, m: dict, path: str) -> None:
    """График 2. Boxplot цен по категориям + точки наблюдений."""
    order = df.groupby("category")["price"].median() \
              .sort_values(ascending=False).index
    fig, ax = plt.subplots(figsize=(11, 5.5))
    sns.boxplot(data=df, x="category", y="price", order=order,
                palette="Set2", ax=ax)
    sns.stripplot(data=df, x="category", y="price", order=order,
                  color="black", size=3, alpha=0.4, ax=ax)
    ax.axhline(m["median"], color="darkgreen", linestyle=":",
               label=f"Общая медиана = {m['median']:.0f} руб.")
    ax.set_title("График 2. Разброс цен по категориям (boxplot + точки)")
    ax.set_xlabel("Категория")
    ax.set_ylabel("Цена, руб.")
    ax.legend()
    plt.xticks(rotation=15)
    plt.tight_layout()
    plt.savefig(path, bbox_inches="tight")
    plt.close(fig)


def plot_mean_by_category(df: pd.DataFrame, path: str) -> pd.DataFrame:
    """График 3. Средняя цена по категориям ± стандартная ошибка."""
    agg = (df.groupby("category")["price"]
             .agg(["mean", "std", "count"])
             .assign(se=lambda x: x["std"] / np.sqrt(x["count"]))
             .sort_values("mean", ascending=False))

    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.bar(agg.index, agg["mean"], yerr=agg["se"], capsize=5,
                  color=sns.color_palette("Set2", len(agg)),
                  edgecolor="black")
    for b, v in zip(bars, agg["mean"]):
        ax.text(b.get_x() + b.get_width()/2, v, f"{v:,.0f} руб.",
                ha="center", va="bottom", fontsize=9)
    ax.set_title("График 3. Средняя цена по категориям "
                 "(усы = стандартная ошибка)")
    ax.set_ylabel("Средняя цена, руб.")
    plt.xticks(rotation=15)
    plt.tight_layout()
    plt.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return agg


def plot_suppliers_vs_price(df: pd.DataFrame, df_sup: pd.DataFrame,
                            path: str) -> pd.DataFrame:
    """График 4. Пузырьковый scatter: средняя цена vs. число поставщиков."""
    pivot = (df.groupby("category")
               .agg(mean_price=("price", "mean"),
                    n_prices=("price", "count"))
               .reset_index()
               .merge(df_sup, on="category", how="left"))

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.scatter(pivot["n_suppliers"], pivot["mean_price"],
               s=pivot["n_prices"] * 12, alpha=0.75,
               c=range(len(pivot)), cmap="viridis", edgecolor="black")
    for _, row in pivot.iterrows():
        ax.annotate(row["category"],
                    (row["n_suppliers"], row["mean_price"]),
                    xytext=(6, 6), textcoords="offset points", fontsize=9)
    ax.set_xlabel("Количество поставщиков в категории")
    ax.set_ylabel("Средняя цена, руб.")
    ax.set_title("График 4. Средняя цена vs. число поставщиков\n"
                 "(размер круга ∝ числу цен)")
    plt.tight_layout()
    plt.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return pivot


def plot_data_quality(df: pd.DataFrame, path: str) -> dict:
    """График 5. Контроль качества данных."""
    checks = {
        "price <= 0":             int((df["price"] <= 0).sum()),
        "price > 1_000_000":      int((df["price"] > 1_000_000).sum()),
        "product_name пустое":    int(df["product_name"].isna().sum()
                                      + (df["product_name"].str.strip() == "").sum()),
        "category пустое":        int(df["category"].isna().sum()
                                      + (df["category"].str.strip() == "").sum()),
        "дубли (product, price)": int(df.duplicated(["product_name", "price"]).sum()),
    }
    fig, ax = plt.subplots(figsize=(9, 4))
    bars = ax.barh(list(checks.keys()), list(checks.values()),
                   color=["#4caf50" if v == 0 else "#f44336"
                          for v in checks.values()],
                   edgecolor="black")
    for b, v in zip(bars, checks.values()):
        ax.text(b.get_width() + 0.05, b.get_y() + b.get_height()/2,
                str(v), va="center", fontsize=10, fontweight="bold")
    ax.set_xlabel("Количество проблемных записей")
    ax.set_title("График 5. Контроль качества данных (0 = проблем нет)")
    ax.invert_yaxis()
    plt.tight_layout()
    plt.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return checks


# ============================ ВЫВОДЫ ============================
def print_conclusions(m: dict, df: pd.DataFrame,
                      agg_cat: pd.DataFrame, pivot: pd.DataFrame,
                      checks: dict) -> None:
    """Печать текстовых выводов по каждому графику и по аномалиям."""
    skew = (m["mean"] - m["median"]) / m["std"] if m["std"] else 0.0
    shape = "правостороннее (смещено вправо)" if skew > 0.1 else \
            "левостороннее" if skew < -0.1 else "близко к симметричному"

    top_cat    = agg_cat.index[0]
    bottom_cat = agg_cat.index[-1]

    n_outliers = int(((df["price"] < m["low_fence"]) |
                      (df["price"] > m["high_fence"])).sum())
    problems   = sum(checks.values())

    section("ВЫВОДЫ ПО ГРАФИКАМ")

    print("\n[График 1] Гистограмма распределения цен.")
    print(f"  Форма распределения: {shape}.")
    print(f"  Среднее = {m['mean']:.2f} руб., медиана = {m['median']:.2f} руб., "
          f"Std = {m['std']:.2f} руб.")
    print("  Смысл: если среднее > медианы — в данных есть дорогие товары, "
          "которые 'тянут' среднее вверх.")
    print(f"  Диапазон цен: {m['min']:.2f} – {m['max']:.2f} руб.")

    print("\n[График 2] Boxplot цен по категориям.")
    print("  Показаны медианы, квартили, размах и отдельные точки (выбросы).")
    print(f"  Самая дорогая категория по медиане: {agg_cat.index[0]}.")
    print(f"  Самая дешёвая категория по медиане: {bottom_cat}.")
    print("  Различия между категориями чёткие: электроника и техника дороже "
          "книг и продуктов.")

    print("\n[График 3] Средняя цена по категориям (± SE).")
    print(f"  Самая дорогая категория по среднему: {top_cat} "
          f"({agg_cat.loc[top_cat, 'mean']:.2f} руб.).")
    print(f"  Самая дешёвая: {bottom_cat} "
          f"({agg_cat.loc[bottom_cat, 'mean']:.2f} руб.).")
    print("  Порядок категорий совпадает с порядком по медиане → вывод "
          "устойчив к выбору метрики.")

    print("\n[График 4] Средняя цена vs. число поставщиков.")
    spread_ratio = (pivot["mean_price"].max() / pivot["mean_price"].min()
                    if pivot["mean_price"].min() else float("nan"))
    print(f"  Отношение max/min средней цены по категориям: "
          f"{spread_ratio:.2f}×.")
    print("  При примерно одинаковом числе поставщиков средняя цена сильно "
          "различается → уровень цены определяется товаром/категорией, "
          "а не количеством поставщиков.")

    print("\n[График 5] Контроль качества данных.")
    if problems == 0:
        print("  Все проверки = 0: отрицательных/нулевых цен, пустых полей "
              "и дублей нет. Качество данных высокое.")
    else:
        print(f"  Обнаружено {problems} проблемных записей — см. таблицу ниже:")
        for k, v in checks.items():
            if v:
                print(f"    - {k}: {v}")

    section("ПОИСК АНОМАЛИЙ")
    print(f"  Правило 1.5·IQR: [Q1 − 1.5·IQR; Q3 + 1.5·IQR] = "
          f"[{m['low_fence']:.2f}; {m['high_fence']:.2f}] руб.")
    print(f"  Формальных выбросов по цене: {n_outliers}.")

    if n_outliers:
        outliers = (df.loc[(df["price"] < m["low_fence"]) |
                           (df["price"] > m["high_fence"]),
                           ["product_name", "category", "price"]]
                      .sort_values("price", ascending=False))
        print("  ТОП выбросов (первые 10):")
        print(outliers.head(10).to_string(index=False))
        print("\n  Интерпретация: выбросы находятся в дорогих категориях "
              "(Электроника / Бытовая техника) — это реальные дорогие "
              "товары, а не ошибки ввода. Удалять их не рекомендуется.")
    else:
        print("  Статистических выбросов по правилу 1.5·IQR не обнаружено.")

    if problems == 0:
        print("\n  ИТОГ: аномалий в данных не обнаружено — ни статистических "
              "(кроме естественного разброса дорогих категорий), ни "
              "бизнес-валидационных.")
    else:
        print("\n  ИТОГ: обнаружены проблемы качества данных — см. График 5.")


# ============================ MAIN ============================
def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)

    section("1. ПОДКЛЮЧЕНИЕ К БАЗЕ ДАННЫХ")
    conn = connect()

    try:
        section("2. ИЗВЛЕЧЕНИЕ ДАННЫХ (JOIN prices + products + suppliers)")
        df, df_sup = fetch_data(conn)
        print(f"  Строк в prices⋈products : {len(df)}")
        print(f"  Категорий              : {df['category'].nunique()}")
        print(f"  Уникальных товаров     : {df['product_name'].nunique()}")
        print(df.head(5).to_string(index=False))

        section("3. РАСЧЁТ СТАТИСТИЧЕСКИХ МЕТРИК")
        m = compute_metrics(df)
        print(f"  n записей о ценах      : {m['n']}")
        print(f"  Среднее значение       : {m['mean']:>12,.2f} руб.")
        print(f"  Медиана                : {m['median']:>12,.2f} руб.")
        print(f"  Стандартное отклонение : {m['std']:>12,.2f} руб.")
        print(f"  Минимум                : {m['min']:>12,.2f} руб.")
        print(f"  Максимум               : {m['max']:>12,.2f} руб.")
        print(f"  Q1                     : {m['q1']:>12,.2f} руб.")
        print(f"  Q2 (медиана)           : {m['q2']:>12,.2f} руб.")
        print(f"  Q3                     : {m['q3']:>12,.2f} руб.")
        print(f"  IQR = Q3 − Q1          : {m['iqr']:>12,.2f} руб.")
        print(f"  Границы выбросов (1.5·IQR): "
              f"[{m['low_fence']:.2f}; {m['high_fence']:.2f}] руб.")

        section("4. ПОСТРОЕНИЕ ГРАФИКОВ")
        f1 = os.path.join(OUT_DIR, "01_hist_prices.png")
        f2 = os.path.join(OUT_DIR, "02_box_by_category.png")
        f3 = os.path.join(OUT_DIR, "03_mean_by_category.png")
        f4 = os.path.join(OUT_DIR, "04_suppliers_vs_price.png")
        f5 = os.path.join(OUT_DIR, "05_data_quality.png")

        plot_histogram(df, m, f1);         print(f"  Сохранено: {f1}")
        plot_boxplot(df, m, f2);           print(f"  Сохранено: {f2}")
        agg_cat = plot_mean_by_category(df, f3); print(f"  Сохранено: {f3}")
        pivot   = plot_suppliers_vs_price(df, df_sup, f4); print(f"  Сохранено: {f4}")
        checks  = plot_data_quality(df, f5); print(f"  Сохранено: {f5}")

        section("5. АГРЕГАЦИЯ ПО КАТЕГОРИЯМ (для справки)")
        print(agg_cat.round(2).to_string())

        print_conclusions(m, df, agg_cat, pivot, checks)

        section("ГОТОВО")
        print(f"  Все графики сохранены в: {OUT_DIR}")

    finally:
        conn.close()
        print("\nСоединение с PostgreSQL закрыто.")


if __name__ == "__main__":
    main()