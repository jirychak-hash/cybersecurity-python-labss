import json
import sqlite3
from contextlib import closing

from .database import BASE_DIR, get_connection, initialize_database
from .schemas import CategoryCreate, RecordCreate


def seed_database() -> None:
    initialize_database()
    seed_path = BASE_DIR / "data" / "seed.json"
    try:
        data = json.loads(seed_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        print(f"Помилка читання початкових даних: {exc}")
        raise SystemExit(1) from exc

    try:
        categories = data["categories"]
        records = data["records"]
        if len(categories) != 3:
            raise ValueError("Початковий набір має містити рівно 3 категорії")
        if len(records) != 8:
            raise ValueError("Початковий набір має містити рівно 8 записів")

        category_models = [
            (item["id"], CategoryCreate.model_validate({"name": item["name"]}))
            for item in categories
        ]
        record_models = [RecordCreate.model_validate(item) for item in records]
        category_ids = {category_id for category_id, _ in category_models}
        if category_ids != {1, 2, 3}:
            raise ValueError("Категорії мають отримати ідентифікатори 1, 2 і 3")
        if any(item.category_id not in category_ids for item in record_models):
            raise ValueError("Запис посилається на невідомий id категорії")
    except (KeyError, TypeError, ValueError) as exc:
        print(f"Помилка початкових даних: {exc}")
        raise SystemExit(1) from exc

    with closing(get_connection()) as connection:
        total = connection.execute(
            "SELECT (SELECT COUNT(*) FROM categories) + (SELECT COUNT(*) FROM records)"
        ).fetchone()[0]
        if total > 0:
            print("База вже заповнена даними. Пропуск.")
            return

        try:
            with connection:
                connection.executemany(
                    "INSERT INTO categories (id, name) VALUES (?, ?)",
                    [
                        (category_id, category.name)
                        for category_id, category in category_models
                    ],
                )
                connection.executemany(
                    """
                    INSERT INTO records
                        (code, title, category_id, value, status)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    [
                        (
                            item.code,
                            item.title,
                            item.category_id,
                            item.value,
                            item.status,
                        )
                        for item in record_models
                    ],
                )
        except (sqlite3.IntegrityError, sqlite3.OperationalError, KeyError) as exc:
            print(f"Помилка початкових даних: {exc}")
            raise SystemExit(1) from exc
    print("Додано 3 категорії та 8 записів.")


if __name__ == "__main__":
    seed_database()
