from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_active_user
from app.models.user import User
from app.models.platform_source import PlatformSource
from app.schemas.platform_source import (
    PlatformSource as PlatformSourceSchema,
    PlatformSourceCreate,
    PlatformSourceUpdate,
)

router = APIRouter()


@router.get("/", response_model=List[PlatformSourceSchema])
def read_platform_sources(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Retrieve platform sources
    """
    platforms = db.query(PlatformSource).offset(skip).limit(limit).all()
    return platforms


@router.post("/", response_model=PlatformSourceSchema)
def create_platform_source(
    *,
    db: Session = Depends(get_db),
    platform_in: PlatformSourceCreate,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Create new platform source
    """
    # Check if platform and keyword combination already exists
    existing = db.query(PlatformSource).filter(
        PlatformSource.platform == platform_in.platform,
        PlatformSource.keyword == platform_in.keyword
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Platform source with this platform and keyword already exists",
        )

    platform = PlatformSource(**platform_in.dict())
    db.add(platform)
    db.commit()
    db.refresh(platform)
    return platform


@router.put("/{id}", response_model=PlatformSourceSchema)
def update_platform_source(
    *,
    db: Session = Depends(get_db),
    id: int,
    platform_in: PlatformSourceUpdate,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Update a platform source
    """
    platform = db.query(PlatformSource).filter(PlatformSource.id == id).first()
    if not platform:
        raise HTTPException(status_code=404, detail="Platform source not found")

    update_data = platform_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(platform, field, value)

    db.add(platform)
    db.commit()
    db.refresh(platform)
    return platform


@router.delete("/{id}", response_model=PlatformSourceSchema)
def delete_platform_source(
    *,
    db: Session = Depends(get_db),
    id: int,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Delete a platform source
    """
    platform = db.query(PlatformSource).filter(PlatformSource.id == id).first()
    if not platform:
        raise HTTPException(status_code=404, detail="Platform source not found")

    db.delete(platform)
    db.commit()
    return platform