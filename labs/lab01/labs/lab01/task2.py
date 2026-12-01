import sys
import os

# Підключаємо спільні дані
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
from shared.student import VARIANT_NUMBER

# Вхідні дані для Варіанту 7
users = {
    "incident_commander": {
        "role": "incident_response",
        "clearance": 4,
        "department": "CSIRT",
        "active": True,
    },
    "malware_analyst": {
        "role": "malware_researcher",
        "clearance": 3,
        "department": "Research",
        "active": True,
    },
    "monitoring_tech": {
        "role": "monitoring",
        "clearance": 2,
        "department": "NOC",
        "active": True,
    },
    "customer_rep": {
        "role": "customer_service",
        "clearance": 1,
        "department": "Customer",
        "active": True,
    },
    "backup_service": {
        "role": "service_account",
        "clearance": 2,
        "department": "System",
        "active": False,
    },
}

resources = [
    ("incident_playbook", 4),
    ("malware_lab", 3),
    ("monitoring_dashboards", 2),
    ("customer_portal", 1),
    ("emergency_procedures", 4),
    ("service_desk", 1),
    ("reverse_engineering", 3),
    ("alert_systems", 2),
    ("escalation_matrix", 3),
    ("knowledge_base", 1),
]

security_levels = ("Public Access", "Authorized", "Privileged", "Critical")
blocked_users = {"backup_service", "deactivated_svc", "policy_violation"}


def print_resources(res_list, levels):
    """Виводить список усіх ресурсів системи із текстовою назвою рівня безпеки."""
    print(f"\n--- Ресурси системи (Варіант {VARIANT_NUMBER}) ---")
    for res_name, level_num in res_list:
        # Індекси в кортежі починаються з 0, тому віднімаємо 1
        level_text = levels[level_num - 1]
        print(f"Ресурс: {res_name:<25} | Рівень: {level_text}")
    print("-" * 55)


def check_access(users_db, res_list, blocked):
    """Перевіряє доступ користувачів до ресурсів за заданим алгоритмом."""
    print("\n--- Результати перевірки доступу ---")

    # Створюємо тестовий список користувачів (додаємо неіснуючого для перевірки умови "User not found")
    test_users = list(users_db.keys()) + ["unknown_hacker", "policy_violation"]

    for username in test_users:
        for res_name, res_level in res_list:
            # Алгоритм перевірки згідно з методичкою
            if username not in users_db:
                status = "DENY (User not found)"
            elif username in blocked:
                status = "DENY (User is blocked)"
            elif not users_db[username]["active"]:
                status = "DENY (Account inactive)"
            elif users_db[username]["clearance"] >= res_level:
                status = "ALLOW"
            else:
                status = "DENY (Insufficient clearance)"

            print(f"user={username:<20} resource={res_name:<25} -> {status}")


# Викликаємо функції окремо
print_resources(resources, security_levels)
check_access(users, resources, blocked_users)
