"""Analytics and reporting API endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.src.database.postgres import get_db
from backend.src.models.acquisition import Acquisition, AcquisitionPhase, AcquisitionStatus

router = APIRouter()


@router.get("/dashboard")
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics."""
    total_acquisitions = db.query(func.count(Acquisition.id)).scalar()

    # Count by phase
    phase_counts = (
        db.query(Acquisition.current_phase, func.count(Acquisition.id))
        .group_by(Acquisition.current_phase)
        .all()
    )

    # Count by status
    status_counts = (
        db.query(Acquisition.status, func.count(Acquisition.id))
        .group_by(Acquisition.status)
        .all()
    )

    # Total estimated value
    total_value = db.query(func.sum(Acquisition.estimated_value)).scalar() or 0

    return {
        "total_acquisitions": total_acquisitions,
        "total_estimated_value": total_value,
        "by_phase": {phase.value: count for phase, count in phase_counts},
        "by_status": {status.value: count for status, count in status_counts},
    }


@router.get("/vector-store-stats")
def get_vector_store_stats():
    """Get vector store statistics."""
    from backend.src.knowledge.vector_store import vector_store

    try:
        stats = vector_store.get_index_stats()
        return stats
    except Exception as e:
        return {"error": str(e)}
