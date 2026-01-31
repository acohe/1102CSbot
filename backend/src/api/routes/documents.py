"""Document management API endpoints."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.src.database.postgres import get_db
from backend.src.models.document import (
    Document,
    DocumentCreate,
    DocumentUpdate,
    DocumentResponse,
)

router = APIRouter()


@router.post("/", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def create_document(
    document: DocumentCreate,
    db: Session = Depends(get_db),
):
    """Create a new document record."""
    db_document = Document(**document.model_dump())

    db.add(db_document)
    db.commit()
    db.refresh(db_document)

    return db_document


@router.get("/acquisition/{acquisition_id}", response_model=List[DocumentResponse])
def list_acquisition_documents(
    acquisition_id: int,
    db: Session = Depends(get_db),
):
    """List all documents for an acquisition."""
    documents = (
        db.query(Document)
        .filter(Document.acquisition_id == acquisition_id)
        .filter(Document.is_current_version == True)
        .all()
    )
    return documents


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: int,
    db: Session = Depends(get_db),
):
    """Get document by ID."""
    document = db.query(Document).filter(Document.id == document_id).first()

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found",
        )

    return document


@router.patch("/{document_id}", response_model=DocumentResponse)
def update_document(
    document_id: int,
    document_update: DocumentUpdate,
    db: Session = Depends(get_db),
):
    """Update document."""
    db_document = db.query(Document).filter(Document.id == document_id).first()

    if not db_document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found",
        )

    # Update fields
    update_data = document_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_document, field, value)

    db.commit()
    db.refresh(db_document)

    return db_document


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
):
    """Delete document."""
    db_document = db.query(Document).filter(Document.id == document_id).first()

    if not db_document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found",
        )

    db.delete(db_document)
    db.commit()

    return None
