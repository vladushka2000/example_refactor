from pydantic import PostgresDsn
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from app.refactor.bases import base_factory
from app.refactor.config import pg_config

pg_config_ = pg_config.pg_config


class AlchemyAsyncEngineFactory(base_factory.BaseFactory[AsyncEngine]):
    """
    Фабрика асинхронного движка соединений для реализации Алхимии
    """

    _engine: AsyncEngine | None = None

    def __init__(self, dsn: PostgresDsn, max_size: int) -> None:
        """
        Инициализировать переменные
        :param dsn: postgres dsn
        :param max_size: максимальное количество доступных соединений
        """

        self._dsn = dsn
        self._max_size = max_size

    @classmethod
    def _create(cls, dsn: PostgresDsn, max_size: int, **kwargs) -> AsyncEngine:
        """
        Создать единственный асинхронный движок соединений
        :param dsn: postgres dsn
        :param max_size: максимальное количество доступных соединений
        :return: объект асинхронного движка соединений
        """

        if cls._engine is None:
            connect_args = dict()

            cls._engine = create_async_engine(
                str(dsn),
                pool_size=max_size,
                echo=pg_config_.db_echo,
                connect_args=connect_args,
                **kwargs
            )

        return cls._engine

    def __call__(self, **kwargs) -> AsyncEngine:
        """
        Создать движок соединений
        :return: объект движка соединений
        """

        return self._create(self._dsn, self._max_size, **kwargs)
