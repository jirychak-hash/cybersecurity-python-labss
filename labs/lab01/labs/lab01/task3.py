"""
Завдання 3: Безпечне хешування, CSV-база та JSON-логування
"""

import sys
import os
import hashlib
import csv
import json
from datetime import datetime
from functools import wraps

# Налаштування шляху для імпорту shared
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
from shared.student import VARIANT_NUMBER

# Вхідні дані для Варіанту 7 (з таблиці методички)
HASH_ALGORITHM = "sha384"
MIN_PASSWORD_LENGTH = 15
# Персональна сіль (варіант доповнений нулями до 5 символів -> "00007")
PERSONAL_SALT = f"{VARIANT_NUMBER:05d}"

# Шляхи до файлів
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
CSV_FILE = os.path.join(DATA_DIR, "users.csv")
LOG_FILE = os.path.join(DATA_DIR, "log.json")

# Автоматичне створення папки data, якщо вона не існує
os.makedirs(DATA_DIR, exist_ok=True)


class ValidationError(Exception):
    """Власний виняток для помилок валідації пароля."""

    pass


def generate_hash(password: str, salt: str = "00000") -> str:
    """Генерує хеш SHA-384 для пароля із сіллю."""
    if not password or not salt:
        raise ValueError("Пароль або сіль не можуть бути порожніми.")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValidationError(
            f"Пароль надто короткий. Мінімум {MIN_PASSWORD_LENGTH} символів."
        )

    # Використовуємо sha384 для 7 варіанту
    hasher = hashlib.sha384()
    hasher.update((password + salt).encode("utf-8"))
    return hasher.hexdigest()


def create_user(username, password):
    """Створює кортеж користувача з хешем пароля."""
    hash_value = generate_hash(password, PERSONAL_SALT)
    return (username, hash_value)


def create_users(users_list):
    """Обробляє список користувачів та записує їх у CSV."""
    with open(CSV_FILE, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["username", "password_hash"])
        for u, p in users_list:
            try:
                user_record = create_user(u, p)
                writer.writerow(user_record)
            except (ValueError, ValidationError) as e:
                print(f"Помилка створення {u}: {e}")


def read_users():
    """Зчитує та виводить вміст бази даних CSV."""
    print("\n[+] Зміст бази даних users.csv:")
    try:
        with open(CSV_FILE, mode="r", encoding="utf-8") as file:
            reader = csv.reader(file)
            header = next(reader)
            print(f"{header[0]:<15} | {header[1]}")
            print("-" * 115)
            for row in reader:
                print(f"{row[0]:<15} | {row[1]}")
    except FileNotFoundError:
        print("Помилка: Файл бази даних ще не створено.")


def log_event(func):
    """Декоратор для логування спроб входу у JSON."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        # Визначаємо ім'я користувача для логу
        username = args[0] if args else kwargs.get("username", "unknown")

        try:
            result_bool = func(*args, **kwargs)
            res_str = "success" if result_bool else "failure"
        except Exception:
            res_str = "failure"
            raise
        finally:
            log_entry = {
                "event": "login",
                "user": username,
                "result": res_str,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "args": args,
                "kwargs": kwargs,
            }

            # Читаємо старі логи (якщо є) і додаємо новий
            log_data = []
            if os.path.exists(LOG_FILE):
                try:
                    with open(LOG_FILE, "r", encoding="utf-8") as f:
                        log_data = json.load(f)
                except (json.JSONDecodeError, IOError):
                    pass

            log_data.append(log_entry)

            try:
                with open(LOG_FILE, "w", encoding="utf-8") as f:
                    json.dump(log_data, f, indent=4, ensure_ascii=False)
            except IOError as e:
                print(f"Помилка запису логу: {e}")

        return result_bool

    return wrapper


@log_event
def login(username: str, password: str) -> bool:
    """Автентифікує користувача, перевіряючи базу CSV."""
    if not username or not password:
        raise ValueError("Логін або пароль не можуть бути порожніми.")

    try:
        with open(CSV_FILE, mode="r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row["username"] == username:
                    expected_hash = row["password_hash"]
                    actual_hash = generate_hash(password, PERSONAL_SALT)
                    return expected_hash == actual_hash
    except FileNotFoundError:
        print("База даних користувачів не знайдена.")

    return False


# ==========================================
# Виконання коду (прямий запуск)
# ==========================================
print(f"--- Завдання 3 (Варіант {VARIANT_NUMBER}) ---")

# 10 записів. Паролі мають бути >= 15 символів.
users_to_register = (
    ("admin", "SuperSecretPassw0rd123!"),
    ("user1", "MyLongPassword1234567"),
    ("guest", "Short1!"),
    ("manager", "ManagerPass!@#2023_long"),
    ("director", "DirectorSecretPass!"),
    ("staff1", "StaffMemberPass2023"),
    ("staff2", "AnotherLongPassword!"),
    ("it_support", "ITSupport_SecurePass1"),
    ("hacker", ""),
    ("auditor", "Auditor_Long_Passw0rd"),
)

# Створюємо базу даних (функція сама перехоплює помилки валідації)
print("\n[+] Створення бази даних...")
create_users(users_to_register)

# Зчитуємо базу даних (викликаємо нову окрему функцію)
read_users()

print("\n[+] Спроби авторизації:")
# Успішна
print(f"Вхід admin (правильний пароль): {login('admin', 'SuperSecretPassw0rd123!')}")
# Неуспішна
print(f"Вхід user1 (неправильний пароль): {login('user1', 'WrongPassword123456789')}")
# Неіснуючий користувач
print(f"Вхід ghost (немає в базі): {login('ghost', 'GhostPassword123456789')}")

print(f"\n[+] Перевір файли у папці: {DATA_DIR}")


# python -m ruff check --fix
# python -m ruff format

# рід юзерс перенести і винести ексепт
