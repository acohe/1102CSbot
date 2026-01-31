"""Document data models."""

from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import Column, DateTime, Enum as SQLEnum, ForeignKey, Integer, String, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from pydantic import BaseModel, Field

Base = declarative_base()


class DocumentType(str, Enum):
    """Types of acquisition documents."""
    # Phase A - Planning
    MARKET_RESEARCH = "Market Research"
    IGCE = "IGCE"
    ACQUISITION_PLAN = "Acquisition Plan"
    SOW_PWS = "SOW/PWS"
    DI_1886 = "DI-1886 Screening Form"

    # Phase B - Solicitation
    SOLICITATION = "Solicitation"
    JUSTIFICATION = "Justification"
    SOURCES_SOUGHT = "Sources Sought"
    AMENDMENT = "Amendment"

    # Phase C - Award Decision
    PRICE_ANALYSIS = "Price Analysis"
    SOURCE_SELECTION = "Source Selection"
    RESPONSIBILITY_DETERMINATION = "Responsibility Determination"

    # Phase D - Award
    CONTRACT = "Contract"
    AWARD_NOTICE = "Award Notice"
    COR_NOMINATION = "COR Nomination"

    # Phase E - Post Award
    INVOICE = "Invoice"
    PAYMENT_RECORD = "Payment Record"
    PERFORMANCE_REPORT = "Performance Report"

    # Phase F - Modifications
    MODIFICATION = "Modification"

    # Compliance
    BUY_INDIAN_DEVIATION = "Buy Indian Deviation"

    # Communication
    EMAIL = "Email"

    # Other
    CHECKLIST = "Checklist"
    OTHER = "Other"


class DocumentStatus(str, Enum):
    """Document status."""
    DRAFT = "Draft"
    IN_REVIEW = "In Review"
    APPROVED = "Approved"
    FINAL = "Final"
    ARCHIVED = "Archived"


# SQLAlchemy ORM Model
class Document(Base):
    """Document database model."""

    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)

    # Relationship
    acquisition_id = Column(Integer, ForeignKey("acquisitions.id"), nullable=False, index=True)

    # Document Information
    document_type = Column(SQLEnum(DocumentType), nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text)
    file_name = Column(String(500))
    file_path = Column(String(1000))
    file_size = Column(Integer)
    mime_type = Column(String(100))

    # Version Control
    version = Column(String(20), default="1.0")
    is_current_version = Column(Boolean, default=True)
    parent_document_id = Column(Integer, ForeignKey("documents.id"), nullable=True)

    # Status
    status = Column(SQLEnum(DocumentStatus), default=DocumentStatus.DRAFT)

    # Generation Metadata
    generated_by_ai = Column(Boolean, default=False)
    template_used = Column(String(500))

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String(200))
    updated_by = Column(String(200))


# Pydantic Models for API
class DocumentBase(BaseModel):
    """Base document schema."""
    document_type: DocumentType
    title: str = Field(..., min_length=1, max_length=500)
    description: Optional[str] = None


class DocumentCreate(DocumentBase):
    """Schema for creating document."""
    acquisition_id: int
    file_name: Optional[str] = None
    template_used: Optional[str] = None


class DocumentUpdate(BaseModel):
    """Schema for updating document."""
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[DocumentStatus] = None
    version: Optional[str] = None


class DocumentResponse(DocumentBase):
    """Schema for document response."""
    id: int
    acquisition_id: int
    file_name: Optional[str] = None
    file_path: Optional[str] = None
    file_size: Optional[int] = None
    status: DocumentStatus
    version: str
    generated_by_ai: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DocumentGenerationRequest(BaseModel):
    """Schema for requesting document generation."""
    acquisition_id: int
    document_type: DocumentType
    template_name: Optional[str] = None
    context_data: Optional[dict] = None
    ai_generate_content: bool = True


class DocumentGenerationResponse(BaseModel):
    """Schema for document generation response."""
    document_id: int
    file_path: str
    status: str
    message: str
