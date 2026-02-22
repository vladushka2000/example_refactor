import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.api import router as api_router
from app.core.database import engine, Base
from app.refactor.api.v2.endpoints import router as refactor_api_router
from app.refactor.di_containers import alchemy_di_container

alchemy_di_container.AlchemyContainer()

# Создаем таблицы (alembic будет делать это лучше, но для простоты)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Recipe Generator API",
    description="API для поиска рецептов по ингредиентам",
    version="1.0.0"
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем роутеры
app.include_router(api_router)
app.include_router(refactor_api_router)

@app.get("/")
def root():
    return {"message": "Welcome to Recipe Generator API", "docs": "/docs"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run("main:app")
