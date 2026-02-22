from dependency_injector.wiring import Provide, inject

from app.refactor.dto import ingredient_dto
from app.refactor.bases.orm import base_alchemy_uow
from app.refactor.di_containers import alchemy_di_container


class IngredientsService:
    """
    Сервис для работы с Ингредиентами
    """

    @inject
    async def list(
        self,
        skip: int | None = None,
        limit: int | None = None,
        search: str = None,
        ingredient_uow: base_alchemy_uow.BaseAlchemyUOW = Provide[
            alchemy_di_container.AlchemyContainer.ingredient_uow
        ],
    ) -> list[ingredient_dto.Ingredient]:
        """
        Получить список Ингредиентов
        :param skip: кол-во для пропуска
        :param limit: кол-во для ограничения
        :param search: ключевое слово для поиска
        :param ingredient_uow: uow для работы с репозиторием Ингредиентов
        :return: список Ингредиентов
        """

        async with ingredient_uow as uow:
            return await uow.repository.list(offset=skip, limit=limit, search=search)  # noqa
