from fastapi import APIRouter, status

from src.api.dependencies import CurrentUserDep
from src.dependencies.recipients import RecipientServDep
from src.schemas.recipients import RecipientCreate, RecipientSchema

router = APIRouter(prefix="/recipients", tags=["Recipients"])


@router.post(
    "/",
    response_model=RecipientSchema,
    status_code=status.HTTP_201_CREATED,
)
async def add_recipient(
        data: RecipientCreate,
        recipient_serv: RecipientServDep,
        current_user: CurrentUserDep,
):
    recipient_db = await recipient_serv.add_recipient(
        email=data.email,
        first_name=data.first_name,
        owner_id=current_user.id,
    )
    return recipient_db


@router.get("/", response_model=list[RecipientSchema])
async def get_recipients_list(
        recipient_serv: RecipientServDep,
        current_user: CurrentUserDep,
):
    return await recipient_serv.get_recipients(current_user.id)


@router.get("/{recipient_id}", response_model=RecipientSchema)
async def get_resipient(
        recipient_id: int,
        recipient_serv: RecipientServDep,
        current_user: CurrentUserDep,
):
    return await recipient_serv.get_recipient(recipient_id, current_user.id)
