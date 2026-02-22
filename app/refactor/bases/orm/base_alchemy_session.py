import abc
from typing import Optional

from sqlalchemy.ext import asyncio as async_alchemy

from app.refactor.factories import alchemy_engine_factory


class BaseAlchemySession(abc.ABC):
    """
    Базовый класс сессии алхимии
    """

    def __init__(self, pg_host: str, engine: alchemy_engine_factory.AlchemyAsyncEngineFactory) -> None:
        """
        Инициализировать переменные
        :param pg_host: хост БД
        :param engine: движок алхимии
        """

        self._pg_host = pg_host
        self._engine = engine()
        self._session_maker: Optional[async_alchemy.async_sessionmaker] = None
        self.session: Optional[async_alchemy.AsyncSession] = None

    @abc.abstractmethod
    def connect(self) -> async_alchemy.AsyncSession:
        """
        Получить сессию алхимии
        :return: сессия алхимии
        """

        raise NotImplementedError

    @abc.abstractmethod
    async def disconnect(self) -> None:
        """
        Закрыть сессию алхимии
        """

        raise NotImplementedError
