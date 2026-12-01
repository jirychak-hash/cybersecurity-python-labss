import hashlib
import os
import re
from datetime import datetime, timezone, timedelta
from dataclasses import dataclass


@dataclass
class LogEntry:
    timestamp: datetime
    username: str
    action: str


class AuditLog:
    def __init__(self):
        self.logs = []

    def add_log(self, username: str, action: str):
        entry = LogEntry(
            timestamp=datetime.now(timezone.utc), username=username, action=action
        )
        self.logs.append(entry)

    def show_all(self):
        for log in self.logs:
            print(
                f"[{log.timestamp.isoformat()}] User: {log.username} | Action: {log.action}"
            )


class Session:
    def __init__(self, ip: str):
        self.ip = ip
        self.login_time = datetime.now(timezone.utc)
        self.last_activity = self.login_time

    def touch(self):
        self.last_activity = datetime.now(timezone.utc)

    def is_active(self, timeout_sec: int) -> bool:
        if timeout_sec <= 0:
            return False
        now = datetime.now(timezone.utc)
        return (now - self.last_activity) <= timedelta(seconds=timeout_sec)


class User:
    ITERATIONS = 100000

    def __init__(self, username: str, email: str, role: str, active: bool = True):
        self.username = username
        self.email = email
        self.role = role
        self.active = active
        self.__password_hash = None
        self.__password_salt = None

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str):
        pattern = r"^[a-zA-Z][a-zA-Z0-9._-]{2,63}@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(pattern, value):
            raise ValueError("Недійсний формат email адреси.")
        self._email = value

    def set_password(self, password: str):
        self.__password_salt = os.urandom(16)
        self.__password_hash = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), self.__password_salt, self.ITERATIONS
        )

    def check_password(self, password: str) -> bool:
        if not self.__password_salt or not self.__password_hash:
            return False
        test_hash = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), self.__password_salt, self.ITERATIONS
        )
        return self.__password_hash == test_hash

    def deactivate(self):
        self.active = False

    def __str__(self):
        return f"User({self.username}, Role: {self.role}, Active: {self.active})"


class Admin(User):
    def __init__(
        self,
        username: str,
        email: str,
        role: str = "Admin",
        active: bool = True,
        permissions=None,
    ):
        super().__init__(username, email, role, active)
        self.permissions = set(permissions) if permissions else set()

    def grant_permission(self, permission: str):
        self.permissions.add(permission)

    def revoke_permission(self, permission: str):
        self.permissions.discard(permission)

    def has_permission(self, permission: str) -> bool:
        return permission in self.permissions

    def __str__(self):
        return f"Admin({self.username}, Permissions: {self.permissions})"


class UserAccount:
    SESSION_TIMEOUT_SEC = 900

    def __init__(self, user: User, audit_log: AuditLog = None):
        self.user = user
        self.session = None
        self.audit_log = audit_log if audit_log else AuditLog()

    def login(self, username: str, password: str, ip: str) -> bool:
        if self.user.username != username or not self.user.active:
            self.audit_log.add_log(username, "login_failure")
            return False

        if self.user.check_password(password):
            self.session = Session(ip)
            self.audit_log.add_log(username, "login_success")
            return True
        else:
            self.audit_log.add_log(username, "login_failure")
            return False

    def is_authenticated(self) -> bool:
        if self.session and self.session.is_active(self.SESSION_TIMEOUT_SEC):
            self.session.touch()
            return True
        return False

    def logout(self):
        if self.session:
            self.audit_log.add_log(self.user.username, "logout")
            self.session = None

    def __getitem__(self, key):
        if key in ["user", "session", "audit_log"]:
            return getattr(self, key)
        raise KeyError(f"Невідомий ключ: {key}")

    def __setitem__(self, key, value):
        if key == "user" and isinstance(value, User):
            self.user = value
        elif key == "session" and (isinstance(value, Session) or value is None):
            self.session = value
        elif key == "audit_log" and isinstance(value, AuditLog):
            self.audit_log = value
        else:
            raise TypeError("Неправильний тип значення або заборонений ключ.")
