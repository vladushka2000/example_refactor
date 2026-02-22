from pydantic import BaseModel, ConfigDict


class BaseDTO(BaseModel):
    """
    Базовый DTO
    """

    model_config = ConfigDict(from_attributes=True)


class ConfigMixin:
    """
    Миксин для DTO
    """

    model_config = ConfigDict(populate_by_name=True)
