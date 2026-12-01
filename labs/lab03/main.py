from contextlib import asynccontextmanager

from fastapi import FastAPI

from shared.student import GROUP_NAME, STUDENT_NAME, VARIANT_NUMBER

from .database import initialize_database
from .routers.categories import router as categories_router
from .routers.records import router as records_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Ініціалізувати структуру бази під час запуску."""
    del app
    initialize_database()
    yield


app = FastAPI(
    title="Облік часу реагування на інциденти",
    description="API варіанта 7: час реагування вимірюється у хвилинах.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/ping", summary="Перевірити доступність API")
def ping() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/student", summary="Отримати дані студента")
def get_student() -> dict[str, str | int]:
    return {
        "student_name": STUDENT_NAME,
        "group_name": GROUP_NAME,
        "variant_number": VARIANT_NUMBER,
    }


app.include_router(categories_router)
app.include_router(records_router)
