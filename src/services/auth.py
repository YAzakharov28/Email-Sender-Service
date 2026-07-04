import jwt
from fastapi import HTTPException, status
from pydantic import ValidationError

from src.core import security, tokens
from src.models import User
from src.repositories.tokens import TokenRedisRepository
from src.repositories.users import UserRepository
from src.schemas.tokens import TokenSchema


class AuthService:
    def __init__(
        self,
        user_repo: UserRepository,
        token_repo: TokenRedisRepository,
    ):
        self.user_repo = user_repo
        self.token_repo = token_repo

    async def login(self, email: str, password: str) -> TokenSchema:
        user_db = await self.user_repo.get_by_email(email)
        if user_db is None or not security.verify_password(
            password, user_db.hashed_password
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        token_pair = await self._issue_tokens(user_id=user_db.id)
        return token_pair

    async def _issue_tokens(self, user_id: int) -> TokenSchema:
        access_token = tokens.create_access_token(user_id)
        refresh_token = tokens.create_refresh_token()
        refresh_hash = tokens.hash_refresh_token(refresh_token)
        refresh_token_ttl_seconds = tokens.get_refresh_token_ttl_seconds()

        await self.token_repo.save_token(
            user_id=user_id,
            token_hash=refresh_hash,
            ttl=refresh_token_ttl_seconds,
        )

        return TokenSchema(access_token=access_token, refresh_token=refresh_token)

    async def get_current_user(self, access_token: str) -> User:
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credentials exception",
            headers={"WWW-Authenticate": "Bearer"},
        )
        try:
            payload = tokens.decode_access_token(access_token)
            user_id = payload.get("sub")
            if user_id is None:
                raise credentials_exception
        except (jwt.PyJWTError, jwt.InvalidTokenError, ValidationError):
            raise credentials_exception
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user_db = await self.user_repo.get_by_id(user_id=int(user_id))
        if user_db is None:
            raise credentials_exception

        return user_db

    async def refresh(self, refresh_token: str) -> TokenSchema:
        refresh_hash = tokens.hash_refresh_token(refresh_token)
        user_id = await self._get_user_id_by_token_hash(refresh_hash)
        user_db = await self.user_repo.get_by_id(user_id)
        if user_db is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found or inactive",
            )

        await self.token_repo.delete_token(refresh_hash)
        token_pair = await self._issue_tokens(user_id=user_db.id)
        return token_pair

    async def _get_user_id_by_token_hash(self, refresh_hash: str) -> int:
        user_id = await self.token_repo.get_user_id_by_token_hash(
            token_hash=refresh_hash
        )
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Refresh token is invalid or has been revoked",
            )
        return user_id

    async def logout(self, refresh_token: str) -> None:
        refresh_hash = tokens.hash_refresh_token(refresh_token)
        await self.token_repo.delete_token(refresh_hash)
