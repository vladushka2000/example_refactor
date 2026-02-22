import dotenv
from pydantic import Field, PostgresDsn
from pydantic_settings import BaseSettings

dotenv.load_dotenv()


class PostgresConfig(BaseSettings):
    """
    Класс настроек для БД
    """

    user: str = Field(
        alias="DB_USER", description="Имя пользователя БД", default="postgres"
    )
    password: str = Field(
        alias="DB_PASS", description="Пароль пользователя БД", default="postgres"
    )
    host: str = Field(
        alias="c", description="Хост подключения к БД", default="localhost"
    )
    port: int = Field(
        alias="DB_PORT",
        description="Порт подключения к БД",
        default=5432,
    )
    db_name: str = Field(alias="DB_NAME", description="Имя БД", default="pp_3_old")

    test_user: str = Field(
        alias="TEST_DB_USER", description="Имя пользователя БД", default="postgres"
    )
    test_password: str = Field(
        alias="TEST_DB_PASS", description="Пароль пользователя БД", default="postgres"
    )
    test_host: str = Field(
        alias="TEST_DB_HOST", description="Хост подключения к БД", default="localhost"
    )
    test_port: int = Field(
        alias="TEST_POSTGRES_PORT", description="Порт подключения к БД", default=5432
    )
    test_db_name: str = Field(alias="TEST_DB_NAME", description="Имя БД", default="tmp")

    connection_pool_size: int = Field(
        alias="SQLALCHEMY_MAX_SESSIONS",
        description="Размер пула соединений",
        default=10,
    )

    db_echo: bool = Field(
        alias="DB_ECHO", description="Логирование запросов", default=False
    )

    @property
    def postgres_dsn(self) -> PostgresDsn:
        """
        Получение url для подключения к Postgres асинхронно
        :return: dsn
        """

        return PostgresDsn.build(
            scheme="postgresql+asyncpg",
            username=self.user,
            password=self.password,
            host=self.host,
            port=self.port,
            path=self.db_name,
        )

    @property
    def test_postgres_dsn(self) -> PostgresDsn:
        """
        Получение url для подключения к тестовой Postgres асинхронно
        :return: dsn
        """

        return PostgresDsn.build(
            scheme="postgresql+asyncpg",
            username=self.test_user,
            password=self.test_password,
            host=self.test_host,
            port=self.test_port,
            path=self.test_db_name,
        )


pg_config = PostgresConfig()
