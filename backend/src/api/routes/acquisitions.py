"""Acquisition management API endpoints."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.src.database.postgres import get_db
from backend.src.models.acquisition import (
    Acquisition,
    AcquisitionCreate,
    AcquisitionUpdate,
    AcquisitionResponse,
    AcquisitionDetail,
)

router = APIRouter()


@router.post("/", response_model=AcquisitionResponse, status_code=status.HTTP_201_CREATED)
def create_acquisition(
    acquisition: AcquisitionCreate,
    db: Session = Depends(get_db),
):
    """Create a new acquisition."""
    # Generate acquisition number
    import uuid
    acquisition_number = f"ACQ-{uuid.uuid4().hex[:8].upper()}"

    # Create acquisition
    db_acquisition = Acquisition(
        acquisition_number=acquisition_number,
        **acquisition.model_dump(),
    )

    db.add(db_acquisition)
    db.commit()
    db.refresh(db_acquisition)

    return db_acquisition


@router.get("/", response_model=List[AcquisitionResponse])
def list_acquisitions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """List all acquisitions."""
    acquisitions = db.query(Acquisition).offset(skip).limit(limit).all()
    return acquisitions


@router.get("/{acquisition_id}", response_model=AcquisitionDetail)
def get_acquisition(
    acquisition_id: int,
    db: Session = Depends(get_db),
):
    """Get acquisition by ID."""
    acquisition = db.query(Acquisition).filter(Acquisition.id == acquisition_id).first()

    if not acquisition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Acquisition {acquisition_id} not found",
        )

    return acquisition


@router.patch("/{acquisition_id}", response_model=AcquisitionResponse)
def update_acquisition(
    acquisition_id: int,
    acquisition_update: AcquisitionUpdate,
    db: Session = Depends(get_db),
):
    """Update acquisition."""
    db_acquisition = db.query(Acquisition).filter(Acquisition.id == acquisition_id).first()

    if not db_acquisition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Acquisition {acquisition_id} not found",
        )

    # Update fields
    update_data = acquisition_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_acquisition, field, value)

    db.commit()
    db.refresh(db_acquisition)

    return db_acquisition


@router.delete("/{acquisition_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_acquisition(
    acquisition_id: int,
    db: Session = Depends(get_db),
):
    """Delete acquisition."""
    db_acquisition = db.query(Acquisition).filter(Acquisition.id == acquisition_id).first()

    if not db_acquisition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Acquisition {acquisition_id} not found",
        )

    db.delete(db_acquisition)
    db.commit()

    return None
