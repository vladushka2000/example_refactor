from dependency_injector import containers, providers

from app.refactor.config import pg_config
from app.refactor.factories import alchemy_engine_factory
from app.refactor.orm import alchemy_session
from app.refactor.orm.repositories import (
    ingredient_repository
)
from app.refactor.orm.uows import single_repo_uow

config = pg_config.pg_config


class AlchemyContainer(containers.DeclarativeContainer):
    """
    DI-контейнер с провайдерами для работы с БД Postgres через сессию Алхимии
    """

    wiring_config = containers.WiringConfiguration(
        packages=["app.refactor.services",],
    )

    engine = providers.Singleton(
        alchemy_engine_factory.AlchemyAsyncEngineFactory,
        config.postgres_dsn,
        config.connection_pool_size,
    )
    session = providers.Factory(
        alchemy_session.AlchemySession, config.postgres_dsn, engine
    )
    test_session = providers.Singleton(
        alchemy_session.AlchemySession, config.test_postgres_dsn, engine
    )
    mock_test_session = providers.Singleton(
        alchemy_session.AlchemyTestSession, config.test_postgres_dsn, engine
    )

    ingredient_repo = providers.Factory(
        ingredient_repository.IngredientRepository,
        session,
    )

    ingredient_uow = providers.Factory(
        single_repo_uow.SingleRepoUOW,
        ingredient_repo,
    )
    ingredient_test_uow = providers.Factory(
        single_repo_uow.TestSingleRepoUOW,
        ingredient_repo,
    )
