from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.database.session import get_db
from backend.app.schemas.license import (
    LicenseCreateRequest, LicenseOut, ActivateLicenseRequest,
)
from backend.app.services import license_service
from backend.app.security.deps import get_current_user, get_current_admin
from backend.app.models.user import User
from backend.app.models.license import License

router = APIRouter(prefix="/api/licenses", tags=["licenses"])


@router.post("", response_model=LicenseOut, status_code=201)
async def create(
    payload: LicenseCreateRequest,
    _: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    lic = await license_service.create_license(
        db, payload.plan, payload.device_limit, payload.expires_days
    )
    return lic


@router.post("/activate", response_model=LicenseOut)
async def activate(
    payload: ActivateLicenseRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        lic = await license_service.activate_license(db, user.id, payload.key)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return lic


@router.get("/me", response_model=list[LicenseOut])
async def my_licenses(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(License).where(License.user_id == user.id))
    return list(result.scalars().all())


# Endpoint Admin: Melihat semua lisensi
@router.get("/admin/all", response_model=list[LicenseOut])
async def all_licenses(
    _: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(License).order_by(License.created_at.desc()))
    return list(result.scalars().all())
