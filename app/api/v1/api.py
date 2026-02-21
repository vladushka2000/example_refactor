from fastapi import APIRouter
from app.api.routes import auth, recipes, ingredients

router = APIRouter(prefix="/api/v1")

router.include_router(auth.router, prefix="/auth", tags=["authentication"])
router.include_router(recipes.router, prefix="/recipes", tags=["recipes"])
router.include_router(ingredients.router, prefix="/ingredients", tags=["ingredients"])