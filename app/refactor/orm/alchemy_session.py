import asyncio
from unittest.mock import MagicMock

from sqlalchemy import inspect
from sqlalchemy.ext import asyncio as async_alchemy

from app.refactor.bases.orm import base_alchemy_session
from app.refactor.factories import alchemy_engine_factory


class AlchemySession(base_alchemy_session.BaseAlchemySession):
    """
    Класс сессии алхимии
    """

    def _connect(self) -> None:
        """
        Получить фабрику сессий
        :return: фабрика сессий
        """

        if self._session_maker is None:
            self._session_maker = async_alchemy.async_sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self._engine,
                class_=async_alchemy.AsyncSession,
                expire_on_commit=False,
            )

        if self.session is None:
            self.session = self._session_maker()

    def connect(self) -> async_alchemy.AsyncSession:
        """
        Получить сессию алхимии
        :return: сессия алхимии
        """

        self._connect()

        return self.session

    async def disconnect(self) -> None:
        """
        Закрыть сессию алхимии
        """

        if self.session:
            await self.session.close()
            self.session = None

        self._session_maker = None


class AlchemyTestSession(AlchemySession):
    def __init__(self, pg_host: str, engine: alchemy_engine_factory.AlchemyAsyncEngineFactory) -> None:
        """
        Инициализировать переменные
        :param pg_host: хост БД
        :param engine: engine Алхимии
        """

        super().__init__(pg_host, engine)

        self._lock = asyncio.Lock()
        self._mock_state = {"committed": False}

    def connect(self) -> async_alchemy.AsyncSession:
        """
        Получить сессию БД
        :return: асинхронная сессия
        """
        if self._session_maker is None:
            self._session_maker = async_alchemy.async_sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self._engine,
                class_=async_alchemy.AsyncSession,
                expire_on_commit=False,
            )

        if not self.session:
            self.session = self._session_maker()
            self._mock()

        return self.session

    async def disconnect(self) -> None:
        """
        Разорвать соединение с БД
        """

        if self.session:
            await self.session.close()
            self.session = None

        self._session_maker = None

    def _mock(self) -> None:
        """
        Сделать моковое взаимодействие с БД
        """

        if self.session is None:
            raise ValueError("Объект сессии не инициализирован")

        original_execute = self.session.execute
        original_close = self.session.close

        async def locked_execute(statement, *args, **kwargs):
            async with self._lock:
                await asyncio.sleep(0.001)

                return await original_execute(statement, *args, **kwargs)

        async def mock_commit():
            async with self._lock:
                print("Mock commit - using flush instead")
                self._mock_state["committed"] = True

                return await self.session.flush()

        async def mock_rollback():
            async with self._lock:
                self._mock_state["committed"] = False
                self.session.expire_all()

                return await asyncio.sleep(0)

        async def locked_close():
            async with self._lock:
                return await original_close()

        self.session.commit = mock_commit
        self.session.rollback = mock_rollback
        self.session.execute = locked_execute
        self.session.close = locked_close

        self.session.get_transaction = MagicMock(return_value=None)
        self.session.in_transaction = MagicMock(return_value=False)

        original_delete = self.session.delete

        async def mock_delete(instance):
            insp = inspect(instance)

            if not insp.persistent:
                self.session.expunge(instance)
            else:
                await original_delete(instance)

            return await asyncio.sleep(0)

        self.session.delete = MagicMock(side_effect=mock_delete)
        self.session.commit = MagicMock(side_effect=self.session.flush)
