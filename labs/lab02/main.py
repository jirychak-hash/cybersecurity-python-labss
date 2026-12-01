import argparse
from labs.lab02.task1 import Admin, AuditLog, UserAccount


def run_demo():
    print("=== Запуск демонстрації Завдання 1 ===")
    audit = AuditLog()
    admin = Admin("admin_user", "admin@domain.com", permissions=["read", "write"])
    admin.set_password("SecurePass123!")
    account = UserAccount(admin, audit)

    print("\nСпроба входу (правильний пароль):")
    success = account.login("admin_user", "SecurePass123!", "192.168.1.100")
    print(f"Успішно: {success}")

    print("\nПеревірка сесії:")
    print(f"Автентифіковано: {account.is_authenticated()}")

    print("\nЖурнал аудиту:")
    audit.show_all()


def main():
    parser = argparse.ArgumentParser(description="Lab 2 Main Entry Point")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    subparsers.add_parser("demo", help="Run OOP demo (Task 1)")
    subparsers.add_parser("analyze", help="Run CLI utility (Task 2)")

    args = parser.parse_args()

    if args.command == "demo":
        run_demo()
    elif args.command == "analyze":
        print("Для запуску аналізатора використовуйте task2.py напряму з аргументами.")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
