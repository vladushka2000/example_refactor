import abc
from typing import TypeVar, Generic

T = TypeVar("T")


class BaseFactory(abc.ABC, Generic[T]):
    """
    Интерфейс фабрики
    """

    @abc.abstractmethod
    def __call__(self, *args, **kwargs) -> T:
        """
        Создать экземпляр объекта
        :return: экземпляр объекта
        """

        raise NotImplementedError
