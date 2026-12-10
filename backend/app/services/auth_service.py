import hashlib
from datetime import datetime, UTC, timedelta
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.models.user import User, RefreshToken
from backend.app.security.passwords import hash_password, verify_password
from backend.app.security.tokens import create_access_token, create_refresh_token
from backend.app.config import settings


def _hash_refresh(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


async def register_user(db: AsyncSession, email: str, username: str, password: str) -> User:
    exists = await db.execute(
        select(User).where((User.email == email) | (User.username == username))
    )
    if exists.scalar_one_or_none():
        raise ValueError("Email atau username sudah terdaftar")

    user = User(
        email=email.lower(),
        username=username,
        password_hash=hash_password(password),
        is_active=True,
    )
    db.add(user)
    await db.flush()
    return user


async def authenticate(db: AsyncSession, email: str, password: str) -> User | None:
    result = await db.execute(select(User).where(User.email == email.lower()))
    user = result.scalar_one_or_none()
    if not user or not verify_password(password, user.password_hash):
        return None
    user.last_login = datetime.now(UTC)
    return user


async def issue_token_pair(db: AsyncSession, user: User) -> tuple[str, str]:
    access = create_access_token(user.id, extra={"username": user.username})
    refresh = create_refresh_token(user.id)

    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash=_hash_refresh(refresh),
            expires_at=datetime.now(UTC) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        )
    )
    return access, refresh


async def rotate_refresh(db: AsyncSession, refresh_token: str) -> tuple[str, str]:
    from backend.app.security.tokens import decode_token

    payload = decode_token(refresh_token)
    if payload.get("type") != "refresh":
        raise ValueError("Bukan refresh token")

    token_hash = _hash_refresh(refresh_token)
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked.is_(False),
        )
    )
    stored = result.scalar_one_or_none()
    if stored is None or stored.expires_at < datetime.now(UTC):
        raise ValueError("Refresh token tidak valid atau kedaluwarsa")

    stored.revoked = True

    result = await db.execute(select(User).where(User.id == stored.user_id))
    user = result.scalar_one()
    return await issue_token_pair(db, user)
