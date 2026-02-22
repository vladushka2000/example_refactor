from app.refactor.bases.orm import base_alchemy_uow


class SingleRepoUOW(
    base_alchemy_uow.BaseAlchemyUOW,
):
    """
    UOW для работы с одним репозиторием
    """

    pass


class TestSingleRepoUOW(
    base_alchemy_uow.TestBaseAlchemyUOW,
):
    """
    Тестовый UOW для работы с одним репозиторием
    """

    pass
