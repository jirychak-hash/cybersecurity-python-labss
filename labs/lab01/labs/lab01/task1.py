import sys
import os
import random

# Налаштування шляху для імпорту shared
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
from shared.student import STUDENT_NAME, VARIANT_NUMBER

# Вхідні дані для Варіанту 7
passwords = [
    "NetworkS3c!",
    "easy",
    "Firewa11@Pass",
    "anonymous",
    "Intrus10n#Detect",
    "sample",
    "Malwar3@Scan",
    "qwerty",
    "Vulnerability",
    "common",
]

criteria = {
    "min_length": 9,
    "require_digits": True,
    "require_upper": True,
    "require_special": True,
}

forbidden_passwords = {"easy", "anonymous", "sample", "qwerty", "common", "password"}


def analyze_passwords(passwords_list, rules, forbidden):
    """Оцінює надійність паролів та виводить результат."""
    print(f"Студент: {STUDENT_NAME} | Варіант: {VARIANT_NUMBER}")
    print("-" * 65)

    # Генерація 3 випадкових індексів і додавання дублікатів (імітація повторного використання)
    random_indices = random.sample(range(len(passwords_list)), 3)
    for idx in random_indices:
        passwords_list.append(passwords_list[idx])

    print(f"{'Пароль':<25} | {'Статус надійності':<15}")
    print("-" * 65)

    for pwd in passwords_list:
        min_len = rules["min_length"]

        has_lower = any(c.islower() for c in pwd)
        has_upper = any(c.isupper() for c in pwd)
        has_digit = any(c.isdigit() for c in pwd)
        has_special = any(not c.isalnum() for c in pwd)

        all_criteria_met = has_lower and has_upper and has_digit and has_special
        met_count = sum([has_lower, has_upper, has_digit, has_special])

        # Перевірка умов за методичкою
        if pwd in forbidden or len(pwd) < min_len:
            status = "Заборонений"
        elif (
            all_criteria_met
            and len(pwd) >= min_len + 4
            and passwords_list.count(pwd) == 1
        ):
            status = "Дуже сильний"
        elif all_criteria_met and len(pwd) < min_len + 4:
            status = "Сильний"
        elif met_count > 1:
            status = "Середній"
        elif met_count >= 1:
            status = "Слабкий"
        else:
            status = "Невідомо"

        print(f"{pwd:<25} | {status:<15}")


# Виклик функції напряму без блоку main
analyze_passwords(passwords, criteria, forbidden_passwords)
