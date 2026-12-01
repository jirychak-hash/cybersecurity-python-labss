import sqlite3
from contextlib import closing
from typing import Iterable

from .database import get_connection


class NotFoundError(Exception):
    pass


class DuplicateError(Exception):
    pass


class CategoryInUseError(Exception):
    pass


def _row_to_dict(row: sqlite3.Row) -> dict:
    return dict(row)


def list_categories() -> list[dict]:
    with closing(get_connection()) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "SELECT id, name FROM categories ORDER BY id"
        ).fetchall()
        return [_row_to_dict(row) for row in rows]


def create_category(name: str) -> dict:
    with closing(get_connection()) as connection:
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                cursor = connection.execute(
                    "INSERT INTO categories (name) VALUES (?)",
                    (name,),
                )
        except sqlite3.IntegrityError as exc:
            raise DuplicateError("Категорія з такою назвою вже існує") from exc
        row = connection.execute(
            "SELECT id, name FROM categories WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()
        return _row_to_dict(row)


def delete_category(category_id: int) -> None:
    with closing(get_connection()) as connection:
        try:
            with connection:
                exists = connection.execute(
                    "SELECT 1 FROM categories WHERE id = ?",
                    (category_id,),
                ).fetchone()
                if exists is None:
                    raise NotFoundError("Категорію не знайдено")
                in_use = connection.execute(
                    "SELECT 1 FROM records WHERE category_id = ? LIMIT 1",
                    (category_id,),
                ).fetchone()
                if in_use is not None:
                    raise CategoryInUseError("Категорія містить записи")
                connection.execute(
                    "DELETE FROM categories WHERE id = ?",
                    (category_id,),
                )
        except sqlite3.IntegrityError as exc:
            raise CategoryInUseError("Категорія містить записи") from exc


def get_record(record_id: int) -> dict | None:
    with closing(get_connection()) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            """
            SELECT r.id, r.code, r.title, r.category_id, r.value, r.status,
                   c.name AS category_name
            FROM records AS r
            JOIN categories AS c ON c.id = r.category_id
            WHERE r.id = ?
            """,
            (record_id,),
        ).fetchone()
        return _row_to_dict(row) if row else None


def list_records(
    *,
    category_id: int | None,
    status: str | None,
    min_value: float | None,
    q: str | None,
    limit: int,
    offset: int,
) -> list[dict]:
    where: list[str] = []
    params: list[object] = []
    if category_id is not None:
        where.append("r.category_id = ?")
        params.append(category_id)
    if status is not None:
        where.append("r.status = ?")
        params.append(status)
    if min_value is not None:
        where.append("r.value >= ?")
        params.append(min_value)
    if q is not None:
        where.append("instr(r.title, ?) > 0")
        params.append(q)

    sql = """
        SELECT r.id, r.code, r.title, r.category_id, r.value, r.status,
               c.name AS category_name
        FROM records AS r
        JOIN categories AS c ON c.id = r.category_id
    """
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY r.id ASC LIMIT ? OFFSET ?"
    params.extend((limit, offset))

    with closing(get_connection()) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(sql, params).fetchall()
        return [_row_to_dict(row) for row in rows]


def create_record(data: dict) -> dict:
    with closing(get_connection()) as connection:
        try:
            with connection:
                cursor = connection.execute(
                    """
                    INSERT INTO records (code, title, category_id, value, status)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        data["code"],
                        data["title"],
                        data["category_id"],
                        data["value"],
                        data["status"],
                    ),
                )
        except sqlite3.IntegrityError as exc:
            message = str(exc).lower()
            if "foreign key" in message:
                raise NotFoundError("Категорію не знайдено") from exc
            raise DuplicateError("Запис із таким code вже існує") from exc
    record_id = cursor.lastrowid
    if record_id is None:
        raise NotFoundError("Не вдалося створити запис")
    record = get_record(record_id)
    if record is None:
        raise NotFoundError("Запис не знайдено")
    return record


def replace_record(record_id: int, data: dict) -> dict:
    with closing(get_connection()) as connection:
        try:
            with connection:
                exists = connection.execute(
                    "SELECT 1 FROM records WHERE id = ?",
                    (record_id,),
                ).fetchone()
                if exists is None:
                    raise NotFoundError("Запис не знайдено")
                cursor = connection.execute(
                    """
                    UPDATE records
                    SET code = ?, title = ?, category_id = ?, value = ?, status = ?
                    WHERE id = ?
                    """,
                    (
                        data["code"],
                        data["title"],
                        data["category_id"],
                        data["value"],
                        data["status"],
                        record_id,
                    ),
                )
                if cursor.rowcount == 0:
                    raise NotFoundError("Запис не знайдено")
        except sqlite3.IntegrityError as exc:
            message = str(exc).lower()
            if "foreign key" in message:
                raise NotFoundError("Категорію не знайдено") from exc
            raise DuplicateError("Запис із таким code вже існує") from exc
    record = get_record(record_id)
    if record is None:
        raise NotFoundError("Запис не знайдено")
    return record


def delete_record(record_id: int) -> None:
    with closing(get_connection()) as connection:
        with connection:
            cursor = connection.execute(
                "DELETE FROM records WHERE id = ?",
                (record_id,),
            )
            if cursor.rowcount == 0:
                raise NotFoundError("Запис не знайдено")


def create_records_bulk(items: Iterable[dict]) -> list[dict]:
    records = list(items)
    codes = [item["code"] for item in records]
    if len(codes) != len(set(codes)):
        raise DuplicateError("У пакеті є дубльований code")

    created_ids: list[int] = []
    with closing(get_connection()) as connection:
        try:
            with connection:
                for item in records:
                    category = connection.execute(
                        "SELECT 1 FROM categories WHERE id = ?",
                        (item["category_id"],),
                    ).fetchone()
                    if category is None:
                        raise NotFoundError("Категорію не знайдено")
                    cursor = connection.execute(
                        """
                        INSERT INTO records (code, title, category_id, value, status)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            item["code"],
                            item["title"],
                            item["category_id"],
                            item["value"],
                            item["status"],
                        ),
                    )
                    record_id = cursor.lastrowid
                    if record_id is None:
                        raise NotFoundError("Не вдалося створити запис")
                    created_ids.append(record_id)
        except sqlite3.IntegrityError as exc:
            raise DuplicateError("Запис із таким code вже існує") from exc

    created_records: list[dict] = []
    for record_id in created_ids:
        record = get_record(record_id)
        if record is None:
            raise NotFoundError("Створений запис не знайдено")
        created_records.append(record)
    return created_records
