from fastapi import APIRouter

from app.refactor.api.v2.endpoints import ingredients_endpoint

router = APIRouter(prefix="/api/v2")

router.include_router(ingredients_endpoint.router,)
