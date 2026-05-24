from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.exceptions import AlreadyExistsError, AuthenticationError
from app.models import User
from app.repositories.users import UserRepository
from app.schemas import Token
from app.security import create_access_token, hash_password, verify_password


class AuthService:
    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self._session = session
        self._settings = settings
        self._users = UserRepository(session)

    async def register(self, email: str, password: str) -> User:
        existing = await self._users.get_by_email(email)
        if existing is not None:
            raise AlreadyExistsError("User with this email already exists")
        user = await self._users.create(email=email, hashed_password=hash_password(password))
        await self._session.commit()
        return user

    async def authenticate(self, email: str, password: str) -> Token:
        user = await self._users.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            raise AuthenticationError("Invalid email or password")
        token, expires_in = create_access_token(user.id, self._settings)
        return Token(access_token=token, expires_in=expires_in)
