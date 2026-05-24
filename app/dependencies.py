from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings, get_settings
from app.database import get_session
from app.exceptions import AuthenticationError
from app.models import User
from app.repositories.users import UserRepository
from app.security import decode_token

_oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

SettingsDep = Annotated[Settings, Depends(get_settings)]
SessionDep = Annotated[AsyncSession, Depends(get_session)]


async def get_current_user(
    token: Annotated[str, Depends(_oauth2_scheme)],
    session: SessionDep,
    settings: SettingsDep,
) -> User:
    subject = decode_token(token, settings)
    try:
        user_id = int(subject)
    except ValueError as exc:
        raise AuthenticationError("Invalid token subject") from exc

    user = await UserRepository(session).get_by_id(user_id)
    if user is None:
        raise AuthenticationError("User no longer exists")
    return user


CurrentUserDep = Annotated[User, Depends(get_current_user)]
