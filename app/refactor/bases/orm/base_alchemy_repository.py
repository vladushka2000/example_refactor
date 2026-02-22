import abc
from typing import Iterable

from app.refactor.bases import base_dto
from app.refactor.bases.orm import base_alchemy_session


class BaseAlchemyRepository(abc.ABC):
    def __init__(
        self,
        session: base_alchemy_session.BaseAlchemySession,
    ) -> None:
        """
        Инициализировать переменные
        :param session: сессия Алхимии
        """

        self.session = session

    async def create(self, *args, **kwargs) -> base_dto.BaseDTO:
        """
        Создать запись
        """

        raise NotImplementedError()

    async def retrieve(self, *args, **kwargs) -> base_dto.BaseDTO | None:
        """
        Получить запись
        """

        raise NotImplementedError()

    async def list(self, *args, **kwargs) -> Iterable[base_dto.BaseDTO]:
        """
        Получить список записей
        """

        raise NotImplementedError()

    async def update(self, *args, **kwargs) -> None:
        """
        Обновить запись
        """

        raise NotImplementedError()

    async def delete(self, *args, **kwargs) -> None:
        """
        Удалить запись
        """

        raise NotImplementedError()
