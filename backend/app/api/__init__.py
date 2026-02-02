from fastapi import APIRouter
from .webhook import router as webhook_router
from .run import router as run_router

router = APIRouter()
router.include_router(webhook_router, prefix="/webhook")
router.include_router(run_router, prefix="/run")
