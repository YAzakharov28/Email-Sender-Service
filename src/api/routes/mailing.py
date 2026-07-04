from fastapi import APIRouter, status

from src.api.dependencies import CurrentUserDep
from src.dependencies.mailing import MailingServDep
from src.schemas.mailing import MailingCreate, MailingSchema, MailingSchemaExtended

router = APIRouter(prefix="/mailings", tags=["Mailings"])


@router.post(
    "/",
    response_model=MailingSchema,
    status_code=status.HTTP_202_ACCEPTED,
)
async def create_mailing(
    data: MailingCreate,
    mailing_serv: MailingServDep,
    current_user: CurrentUserDep,
):
    new_mailing = await mailing_serv.create_mailing(
        title=data.title,
        text_content=data.text_content,
        author_id=current_user.id,
    )
    return new_mailing


@router.get("/", response_model=list[MailingSchema])
async def get_user_mailings(
    mailing_serv: MailingServDep,
    current_user: CurrentUserDep,
):
    mailings_list = await mailing_serv.get_user_mailings(current_user.id)
    return mailings_list


@router.get("/{mailing_id}", response_model=MailingSchemaExtended)
async def get_mailing_status(
    mailing_id: int,
    mailing_serv: MailingServDep,
    current_user: CurrentUserDep,
):
    mailing_extended = await mailing_serv.get_mailing_status(
        mailing_id=mailing_id,
        author_id=current_user.id,
    )
    return mailing_extended
