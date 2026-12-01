from fastapi import APIRouter, HTTPException, Path, status

from .. import repository
from ..schemas import CategoryCreate, CategoryRead

router = APIRouter(tags=["categories"])


@router.get(
    "/categories", response_model=list[CategoryRead], summary="Список категорій"
)
def list_categories() -> list[dict]:
    return repository.list_categories()


@router.post(
    "/categories",
    response_model=CategoryRead,
    status_code=status.HTTP_201_CREATED,
    summary="Створити категорію",
)
def create_category(payload: CategoryCreate) -> dict:
    try:
        return repository.create_category(payload.name)
    except repository.DuplicateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.delete(
    "/categories/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Видалити порожню категорію",
)
def delete_category(category_id: int = Path(gt=0)) -> None:
    try:
        repository.delete_category(category_id)
    except repository.NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except repository.CategoryInUseError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
