from fastapi import APIRouter

from app.refactor.api.v2.schemas import ingredient_schema
from app.refactor.services import ingredients_service

router = APIRouter(prefix="/ingredients", tags=["ingredients"],)


@router.get("/", response_model=list[ingredient_schema.Ingredient])
async def get_ingredients(
    skip: int = 0,
    limit: int = 100,
    search: str = None,
) -> list[ingredient_schema.Ingredient]:
    """
    Получить список Ингредиентов
    :param skip: кол-во для пропуска
    :param limit: кол-во для ограничения
    :param search: ключевое слово для поиска
    :return: список Ингредиентов
    """

    result = await ingredients_service.IngredientsService().list(skip=skip, limit=limit, search=search)

    return [
        ingredient_schema.Ingredient(
            id=item.id,
            name=item.name,
        )
        for item in result
    ]
