from fastapi import APIRouter

from src.api.routes import users, auth, recipients, mailing

router = APIRouter(prefix="/api")

router.include_router(users.router)
router.include_router(auth.router)
router.include_router(recipients.router)
router.include_router(mailing.router)