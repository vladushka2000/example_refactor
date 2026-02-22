from __future__ import annotations  # noqa

from typing import Generic, TypeVar

from sqlalchemy.ext import asyncio as async_alchemy

from app.refactor.bases.orm import base_alchemy_repository

R = TypeVar("R", bound=base_alchemy_repository.BaseAlchemyRepository)
init_error = ValueError("Объект транзакции не инициализирован")


class BaseAlchemyUOW(Generic[R]):
    """
    UOW для работы с репозиториями Алхимии
    """

    def __init__(self, repository: R) -> None:
        """
        Инициализировать переменные
        :param repository: репозиторий Алхимии
        """

        self._transaction: async_alchemy.AsyncSession | None = None
        self._is_transaction_commited = False

        self.repository = repository

    async def __aenter__(self) -> BaseAlchemyUOW[R]:
        """
        Войти в контекстный менеджер
        :return: объект UOW
        """

        self._transaction = self.repository.session.connect()

        if not self._transaction.in_transaction():
            await self._transaction.begin()

        self._is_transaction_commited = False

        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """
        Сделать откат изменений
        """

        if exc_type is not None:
            await self.rollback()
        else:
            await self.repository.session.disconnect()

    async def commit(self) -> None:
        """
        Сделать коммит изменений
        """

        if self._transaction is None:
            raise init_error

        await self._transaction.commit()
        self._is_transaction_commited = True

    async def rollback(self) -> None:
        """
        Сделать откат изменений
        """

        if self._transaction is None:
            raise init_error

        if not self._is_transaction_commited:
            await self._transaction.rollback()

        await self.repository.session.disconnect()


class TestBaseAlchemyUOW(BaseAlchemyUOW[R], Generic[R]):
    """
    Тестовый UOW для асинхронной реализации Алхимии
    """

    def __init__(self, repository: R):
        """
        Инициализировать переменные
        :param repository: репозиторий
        """

        super().__init__(repository)

    async def __aenter__(self) -> TestBaseAlchemyUOW[R]:
        """
        Войти в контекстный менеджер
        :return: объект UOW
        """

        self._transaction = self.repository.session.connect()

        return self

    async def commit(self) -> None:
        """
        Сделать коммит изменений
        """

        await self._transaction.commit()

    async def rollback(self) -> None:
        """
        Сделать откат изменений
        """

        if self._transaction:
            await self._transaction.rollback()

        await self.repository.session.disconnect()


class BaseAlchemyMultipleReposUOW(Generic[R]):
    """
    UOW для работы с несколькими репозиториями Алхимии
    """

    def __init__(self) -> None:
        """
        Инициализировать переменные
        """

        self._transaction: async_alchemy.AsyncSession | None = None
        self._is_transaction_commited = False

        self.repositories: dict[str, R] = dict()

        # используем lead-репозиторий для получения общей транзакции
        self._lead_repo: R | None = None

    def add_repositories(self, **repos: R) -> None:
        """
        Добавить репозитории
        :param repos: словарь: ключ - название, значение - репозиторий
        """

        self.repositories.update(repos)
        self._lead_repo = next(iter(self.repositories.values()))

        for repo in self.repositories.values():
            repo.session = self._lead_repo.session

    async def __aenter__(self) -> BaseAlchemyMultipleReposUOW:
        """
        Войти в контекстный менеджер
        :return: объект UOW
        """

        if not self.repositories or not self._lead_repo:
            raise ValueError("Репозитории не переданы")

        self._transaction = self._lead_repo.session.connect()

        if not self._transaction.in_transaction():
            await self._transaction.begin()

        self._is_transaction_commited = False

        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """
        Сделать откат изменений
        """

        if exc_type is not None:
            await self.rollback()
        else:
            await self._lead_repo.session.disconnect()

    async def commit(self) -> None:
        """
        Сделать коммит изменений
        """

        if self._transaction is None:
            raise init_error

        await self._transaction.commit()
        self._is_transaction_commited = True

    async def rollback(self) -> None:
        """
        Сделать откат изменений
        """

        if self._transaction is None:
            raise init_error

        if not self._is_transaction_commited:
            await self._transaction.rollback()

        await self._lead_repo.session.disconnect()
