from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import class_mapper, ColumnProperty

from app.refactor.bases.orm import base_alchemy_repository
from app.refactor.dto import ingredient_dto
from app.refactor.orm.models import ingredient_orm


class IngredientRepository(base_alchemy_repository.BaseAlchemyRepository):
    """
    Репозиторий для работы с объектами Ингредиентов
    """

    alchemy_model = ingredient_orm.IngredientORM

    async def create(self, ingredient: ingredient_dto.IngredientBase) -> ingredient_dto.Ingredient:
        """
        Создать объект Ингредиента
        :param ingredient: данные для создания Ингредиента
        :return: объект Ингредиента
        """

        session = self.session.connect()

        db_obj = self.alchemy_model(**ingredient.model_dump())
        session.add(db_obj)

        await session.flush()
        await session.refresh(db_obj)

        return ingredient_dto.Ingredient.model_validate(db_obj)

    async def retrieve(
        self,
        ingredient_id: int,
    ) -> ingredient_dto.Ingredient | None:
        """
        Получить запись об Ингредиенте
        :param ingredient_id: идентификатор Ингредиента
        :return: объект Attachment
        """

        session = self.session.connect()
        query = select(self.alchemy_model).filter(self.alchemy_model.id == ingredient_id)  # noqa

        res = await session.execute(query)
        res = res.scalar_one_or_none()

        if res:
            return ingredient_dto.Ingredient.model_validate(res)

        return None

    async def list(
        self,
        ingredients_ids: Optional[List[int]] = None,
        limit: int | None = None,
        offset: int | None = None,
        search: str | None = None,
    ) -> list[ingredient_dto.Ingredient]:
        """
        Получить список Ингредиентов
        :param ingredients_ids: Идентификаторы Ингредиентов
        :param limit: ограничение на кол-во записей
        :param offset: пропуск на кол-во записей
        :param search: ключевое слово для поиска
        :return: список Ингредиентов
        """

        session = self.session.connect()
        query = select(self.alchemy_model)

        if ingredients_ids:
            query = query.filter(self.alchemy_model.id.in_(ingredients_ids))

        if limit:
            query = query.limit(limit)

        if offset:
            query = query.offset(offset)

        if search:
            query = query.filter(self.alchemy_model.name.ilike(f"%{search}%"))

        res = await session.execute(query)
        res = res.scalars().all()

        return [
            ingredient_dto.Ingredient.model_validate(item)
            for item in res
        ]

    async def update(self, ingredient_data: ingredient_dto.Ingredient) -> None:
        """
        Обновить данные Ингредиента
        """

        session = self.session.connect()

        query = select(self.alchemy_model).filter(self.alchemy_model.id == ingredient_data.id)  # noqa
        db_obj = await session.execute(query)
        db_obj = db_obj.scalar_one_or_none()

        if not db_obj:
            raise ValueError("Объект не был найден")

        update_data = ingredient_data.model_dump(exclude_unset=True)

        for field in (
            prop.key
            for prop in class_mapper(self.alchemy_model).iterate_properties
            if isinstance(prop, ColumnProperty)
        ):
            if field in update_data:
                setattr(db_obj, field, update_data[field])

        session.add(db_obj)

        await session.flush()
        await session.refresh(db_obj)

    async def delete(self, ingredient_id: int) -> None:
        """
        Удалить объект Ингредиента
        :param ingredient_id: идентификатор Ингредиента
        """

        session = self.session.connect()
        query = delete(self.alchemy_model).where(self.alchemy_model.id == ingredient_id)  # noqa
        await session.execute(query)
