# Лабораторна робота №3

## Предметна область

Варіант 7 — облік часу реагування на інциденти. Значення `value`
вимірюється у хвилинах, поріг реагування дорівнює 30 хвилинам.
Категорії: `account`, `network`, `endpoint`.

## Встановлення

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
```

## Створення та заповнення бази

```powershell
python -m labs.lab03.database
python -m labs.lab03.seed
```

Повторний запуск seed не змінює непорожню базу.

## Запуск API

```powershell
python -m uvicorn labs.lab03.main:app --reload --host 127.0.0.1 --port 8000
```

Swagger UI: `http://127.0.0.1:8000/docs`

## Приклади запитів

```powershell
Invoke-RestMethod "http://127.0.0.1:8000/ping"
Invoke-RestMethod "http://127.0.0.1:8000/records?category_id=1&status=new&limit=5&offset=0"
Invoke-RestMethod "http://127.0.0.1:8000/categories"
```
