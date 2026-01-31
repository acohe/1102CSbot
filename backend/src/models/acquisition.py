"""Acquisition data models."""

from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import Column, DateTime, Enum as SQLEnum, Float, Integer, String, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from pydantic import BaseModel, Field

Base = declarative_base()


class AcquisitionPhase(str, Enum):
    """Acquisition lifecycle phases."""
    PHASE_A_PLANNING = "A - Acquisition Planning"
    PHASE_B_SOLICITATION = "B - Solicitation"
    PHASE_C_AWARD_DECISION = "C - Award Decision"
    PHASE_D_AWARD = "D - Award"
    PHASE_E_POST_AWARD = "E - Post Award"
    PHASE_F_MODIFICATIONS = "F - Modifications"
    CLOSED = "Closed"


class AcquisitionType(str, Enum):
    """Types of acquisitions."""
    MICRO_PURCHASE = "Micro-Purchase"
    SIMPLIFIED = "Simplified Acquisition"
    FORMAL = "Formal Acquisition"
    BPA = "Blanket Purchase Agreement"
    IDIQ = "IDIQ"
    TASK_ORDER = "Task Order"
    DELIVERY_ORDER = "Delivery Order"


class ContractType(str, Enum):
    """Contract types."""
    FIRM_FIXED_PRICE = "Firm Fixed Price"
    TIME_AND_MATERIALS = "Time and Materials"
    LABOR_HOUR = "Labor Hour"
    COST_PLUS_FIXED_FEE = "Cost Plus Fixed Fee"
    COST_PLUS_AWARD_FEE = "Cost Plus Award Fee"


class AcquisitionStatus(str, Enum):
    """Acquisition status."""
    DRAFT = "Draft"
    IN_PROGRESS = "In Progress"
    PENDING_APPROVAL = "Pending Approval"
    APPROVED = "Approved"
    AWARDED = "Awarded"
    CLOSED = "Closed"
    CANCELLED = "Cancelled"


# SQLAlchemy ORM Model
class Acquisition(Base):
    """Acquisition database model."""

    __tablename__ = "acquisitions"

    id = Column(Integer, primary_key=True, index=True)

    # Basic Information
    acquisition_number = Column(String(100), unique=True, index=True, nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text)

    # Classification
    acquisition_type = Column(SQLEnum(AcquisitionType), nullable=False)
    contract_type = Column(SQLEnum(ContractType))
    current_phase = Column(SQLEnum(AcquisitionPhase), default=AcquisitionPhase.PHASE_A_PLANNING)
    status = Column(SQLEnum(AcquisitionStatus), default=AcquisitionStatus.DRAFT)

    # Financial
    estimated_value = Column(Float)
    actual_value = Column(Float)

    # Dates
    requirement_date = Column(DateTime)
    award_date = Column(DateTime)
    performance_start_date = Column(DateTime)
    performance_end_date = Column(DateTime)

    # Compliance
    buy_indian_applicable = Column(String(10))  # Yes/No/TBD
    buy_indian_deviation = Column(String(10))  # Yes/No
    set_aside = Column(String(100))  # Buy Indian, 8(a), SDVOSB, etc.

    # Organization
    requesting_office = Column(String(200))
    contracting_officer = Column(String(200))
    contracting_specialist = Column(String(200))
    cor_name = Column(String(200))

    # Additional Data (JSON for flexibility)
    metadata_json = Column(JSON)

    # e-File
    efile_path = Column(String(500))

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String(200))
    updated_by = Column(String(200))


# Pydantic Models for API
class AcquisitionBase(BaseModel):
    """Base acquisition schema."""
    title: str = Field(..., min_length=1, max_length=500)
    description: Optional[str] = None
    acquisition_type: AcquisitionType
    contract_type: Optional[ContractType] = None
    estimated_value: Optional[float] = None
    requirement_date: Optional[datetime] = None
    requesting_office: Optional[str] = None
    buy_indian_applicable: Optional[str] = "TBD"


class AcquisitionCreate(AcquisitionBase):
    """Schema for creating acquisition."""
    pass


class AcquisitionUpdate(BaseModel):
    """Schema for updating acquisition."""
    title: Optional[str] = None
    description: Optional[str] = None
    current_phase: Optional[AcquisitionPhase] = None
    status: Optional[AcquisitionStatus] = None
    estimated_value: Optional[float] = None
    actual_value: Optional[float] = None
    award_date: Optional[datetime] = None
    performance_start_date: Optional[datetime] = None
    performance_end_date: Optional[datetime] = None
    contracting_officer: Optional[str] = None
    contracting_specialist: Optional[str] = None
    cor_name: Optional[str] = None
    buy_indian_deviation: Optional[str] = None
    set_aside: Optional[str] = None


class AcquisitionResponse(AcquisitionBase):
    """Schema for acquisition response."""
    id: int
    acquisition_number: str
    current_phase: AcquisitionPhase
    status: AcquisitionStatus
    efile_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AcquisitionDetail(AcquisitionResponse):
    """Detailed acquisition schema."""
    actual_value: Optional[float] = None
    award_date: Optional[datetime] = None
    performance_start_date: Optional[datetime] = None
    performance_end_date: Optional[datetime] = None
    contracting_officer: Optional[str] = None
    contracting_specialist: Optional[str] = None
    cor_name: Optional[str] = None
    buy_indian_deviation: Optional[str] = None
    set_aside: Optional[str] = None
    metadata_json: Optional[dict] = None
    created_by: Optional[str] = None
    updated_by: Optional[str] = None
