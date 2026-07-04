from fastapi import APIRouter, status

from src.api.dependencies import CurrentUserDep
from src.dependencies.users import UserServDep
from src.schemas.users import UserRegistry, UserSchema

router = APIRouter(prefix="/users", tags=["Users"])


@router.post(
    "/",
    response_model=UserSchema,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    data: UserRegistry,
    user_service: UserServDep,
):
    user = await user_service.registry(data.email, data.password)
    return user


@router.get("/me", response_model=UserSchema)
async def me(current_user: CurrentUserDep):
    return current_user
