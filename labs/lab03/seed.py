import json
import sqlite3
from contextlib import closing

from .database import BASE_DIR, get_connection, initialize_database


def seed_database() -> None:
    initialize_database()
    seed_path = BASE_DIR / "data" / "seed.json"
    data = json.loads(seed_path.read_text(encoding="utf-8"))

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
                    [(item["id"], item["name"]) for item in data["categories"]],
                )
                connection.executemany(
                    """
                    INSERT INTO records
                        (code, title, category_id, value, status)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    [
                        (
                            item["code"],
                            item["title"],
                            item["category_id"],
                            item["value"],
                            item["status"],
                        )
                        for item in data["records"]
                    ],
                )
        except (sqlite3.IntegrityError, sqlite3.OperationalError, KeyError) as exc:
            print(f"Помилка початкових даних: {exc}")
            raise SystemExit(1) from exc
    print("Додано 3 категорії та 8 записів.")


if __name__ == "__main__":
    seed_database()
