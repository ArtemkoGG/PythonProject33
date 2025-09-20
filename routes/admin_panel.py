from fastapi import Depends, APIRouter, HTTPException, Query, status
from sqlalchemy import select, or_
from pydantic import BaseModel
from typing import Optional

from models.models import RepairRequest, RequestStatus, User, ServiceRecord
from schemas.admin_panel import RequestStatusUpdate
from schemas.repairs import RepairRequestOut
from settings import get_db
from tools.auth import require_admin
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/admin")


# Визначте модель для створення запису про сервіс
class ServiceRecordCreate(BaseModel):
    pay: float
    parts_used: str
    warranty_info: str
    warranty_period_days: int

    class Config:
        from_attributes = True


@router.get("/user/admin/me")
async def only_for_admin(current_user_admin: User = Depends(require_admin)):
    return {"is_admin": True, "user": current_user_admin.username}


@router.put("/{repair_id}/change/status", response_model=RepairRequestOut)
async def change_request_status(
        repair_id: int,
        status_update: RequestStatusUpdate,
        db: AsyncSession = Depends(get_db),
        current_user_admin: User = Depends(require_admin),
):
    stmt = select(RepairRequest).filter(RepairRequest.id == repair_id)
    request = await db.scalar(stmt)

    if not request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Request not found"
        )

    if (
            request.status == RequestStatus.NEW
            and status_update.new_status == RequestStatus.IN_PROGRESS
    ):
        request.admin_id = current_user_admin.id

    request.status = status_update.new_status
    await db.commit()
    await db.refresh(request)

    return request


@router.get("/repairs", response_model=list[RepairRequestOut])
async def get_all_requests_status_new(
        new: bool = Query(True),
        db: AsyncSession = Depends(get_db),
        current_user_admin: User = Depends(require_admin),
):
    stmt = select(RepairRequest)
    if new:
        stmt = stmt.where(RepairRequest.status == RequestStatus.NEW)

    result = await db.scalars(stmt)
    requests = result.all()
    return requests


@router.get("/self/repairs", response_model=list[RepairRequestOut])
async def get_all_requests_status_cmi(
        active: bool = Query(True),
        db: AsyncSession = Depends(get_db),
        current_admin: User = Depends(require_admin),
):
    stmt = select(RepairRequest).where(RepairRequest.admin_id == current_admin.id)

    if active:
        stmt = stmt.filter(
            or_(
                RepairRequest.status == RequestStatus.IN_PROGRESS,
                RepairRequest.status == RequestStatus.MESSAGE
            )
        )

    result = await db.scalars(stmt)
    requests = result.all()
    return requests


@router.post("/repair/{repair_id}/change/service_garanty", response_model=RepairRequestOut)
async def create_service_record_with_garanty(
        repair_id: int,
        service_data: ServiceRecordCreate,
        db: AsyncSession = Depends(get_db),
        current_admin: User = Depends(require_admin),
):
    stmt = select(RepairRequest).filter(RepairRequest.id == repair_id)
    request = await db.scalar(stmt)

    if not request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repair request not found"
        )

    new_service = ServiceRecord(
        pay=service_data.pay,
        parts_used=service_data.parts_used,
        warranty_info=service_data.warranty_info,
        warranty_period_days=service_data.warranty_period_days,
        request_id=repair_id
    )

    db.add(new_service)
    request.status = RequestStatus.COMPLETED
    await db.commit()
    await db.refresh(request)

    return request