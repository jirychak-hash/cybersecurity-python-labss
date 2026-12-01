from typing import Literal

from fastapi import APIRouter, Body, HTTPException, Path, Query, status

from .. import repository
from ..schemas import RecordCreate, RecordRead, RecordReplace

router = APIRouter(tags=["records"])
StatusType = Literal["new", "in_progress", "done"]


def _conflict(exc: Exception) -> HTTPException:
    return HTTPException(status_code=409, detail=str(exc))


@router.get("/records", response_model=list[RecordRead], summary="Список записів")
def list_records(
    category_id: int | None = Query(default=None, gt=0),
    status_filter: StatusType | None = Query(default=None, alias="status"),
    min_value: float | None = Query(default=None, ge=0),
    q: str | None = Query(default=None, min_length=1, max_length=120),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[dict]:
    return repository.list_records(
        category_id=category_id,
        status=status_filter,
        min_value=min_value,
        q=q,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/records/{record_id}",
    response_model=RecordRead,
    summary="Отримати запис",
)
def get_record(record_id: int = Path(gt=0)) -> dict:
    record = repository.get_record(record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return record


@router.post(
    "/records",
    response_model=RecordRead,
    status_code=status.HTTP_201_CREATED,
    summary="Створити запис",
)
def create_record(payload: RecordCreate) -> dict:
    try:
        return repository.create_record(payload.model_dump())
    except repository.NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except repository.DuplicateError as exc:
        raise _conflict(exc) from exc


@router.put("/records/{record_id}", response_model=RecordRead, summary="Замінити запис")
def replace_record(payload: RecordReplace, record_id: int = Path(gt=0)) -> dict:
    try:
        return repository.replace_record(record_id, payload.model_dump())
    except repository.NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except repository.DuplicateError as exc:
        raise _conflict(exc) from exc


@router.delete(
    "/records/{record_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Видалити запис",
)
def delete_record(record_id: int = Path(gt=0)) -> None:
    try:
        repository.delete_record(record_id)
    except repository.NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post(
    "/records/bulk",
    response_model=list[RecordRead],
    status_code=status.HTTP_201_CREATED,
    summary="Пакетно створити записи",
)
def create_records_bulk(
    items: list[RecordCreate] = Body(min_length=1, max_length=100),
) -> list[dict]:
    try:
        return repository.create_records_bulk([item.model_dump() for item in items])
    except repository.NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except repository.DuplicateError as exc:
        raise _conflict(exc) from exc
