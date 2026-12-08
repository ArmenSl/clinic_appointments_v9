import logging
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from pydantic_classes import *
from sql_alchemy import *
from database import get_db, integrity_error_detail
from bal_stdlib import *

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/prescription/", response_model=None, tags=["Prescription"])
def get_all_prescription(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Prescription)
        query = query.options(joinedload(Prescription.appointment))
        prescription_list = query.all()

        # Serialize with relationships included
        result = []
        for db_prescription in prescription_list:
            item_dict = db_prescription.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)
            if db_prescription.appointment:
                related_obj = db_prescription.appointment
                related_dict = related_obj.__dict__.copy()
                related_dict.pop('_sa_instance_state', None)
                item_dict['appointment'] = related_dict
            else:
                item_dict['appointment'] = None


            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Prescription).all()


@router.get("/prescription/count/", response_model=None, tags=["Prescription"])
def get_count_prescription(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Prescription entities"""
    count = database.query(Prescription).count()
    return {"count": count}


@router.get("/prescription/paginated/", response_model=None, tags=["Prescription"])
def get_paginated_prescription(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Prescription entities"""
    total = database.query(Prescription).count()
    prescription_list = database.query(Prescription).offset(skip).limit(limit).all()
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": prescription_list
    }
@router.get("/prescription/search/", response_model=None, tags=["Prescription"])
def search_prescription(
    dosage: str = None,
    instructions: str = None,
    medication: str = None,
    database: Session = Depends(get_db)
) -> list:
    """Search Prescription entities by attributes"""
    query = database.query(Prescription)

    if dosage is not None:
        query = query.filter(Prescription.dosage.ilike(f"%{dosage}%"))
    if instructions is not None:
        query = query.filter(Prescription.instructions.ilike(f"%{instructions}%"))
    if medication is not None:
        query = query.filter(Prescription.medication.ilike(f"%{medication}%"))

    results = query.all()
    return results


@router.get("/prescription/{prescription_id}/", response_model=None, tags=["Prescription"])
async def get_prescription(prescription_id: int, database: Session = Depends(get_db)) -> Prescription:
    db_prescription = database.query(Prescription).filter(Prescription.id == prescription_id).first()
    if db_prescription is None:
        raise HTTPException(status_code=404, detail="Prescription not found")

    response_data = {
        "prescription": db_prescription,
}
    return response_data



@router.post("/prescription/", response_model=None, tags=["Prescription"])
async def create_prescription(prescription_data: PrescriptionCreate, database: Session = Depends(get_db)) -> Prescription:

    if prescription_data.appointment is not None:
        related_appointment = database.query(Appointment).filter(Appointment.id == prescription_data.appointment).first()
        if not related_appointment:
            raise HTTPException(status_code=400, detail="Appointment not found")
    else:
        raise HTTPException(status_code=400, detail="Appointment ID is required")

    db_prescription = Prescription(
        dosage=prescription_data.dosage,        instructions=prescription_data.instructions,        medication=prescription_data.medication,        appointment_id=prescription_data.appointment        )

    database.add(db_prescription)
    database.flush()
    database.refresh(db_prescription)





    database.commit()
    database.refresh(db_prescription)
    return db_prescription


@router.post("/prescription/bulk/", response_model=None, tags=["Prescription"])
async def bulk_create_prescription(items: list[PrescriptionCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Prescription entities at once"""
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item
            if not item_data.appointment:
                raise ValueError("Appointment ID is required")

            db_prescription = Prescription(
                dosage=item_data.dosage,                instructions=item_data.instructions,                medication=item_data.medication,                appointment_id=item_data.appointment            )
            database.add(db_prescription)
            database.flush()  # Get ID without committing
            created_items.append(db_prescription.id)
        except ValueError as e:
            errors.append({"index": idx, "error": str(e)})
        except IntegrityError as e:
            # The driver's text goes to the log; a failed flush ends the session's work.
            logger.error("Bulk creation of Prescription failed at item %s: %s", idx, e)
            errors.append({"index": idx, "error": integrity_error_detail(e)})
            break

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Prescription entities"
    }


@router.delete("/prescription/bulk/", response_model=None, tags=["Prescription"])
async def bulk_delete_prescription(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Prescription entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_prescription = database.query(Prescription).filter(Prescription.id == item_id).first()
        if db_prescription:
            conflict = prescription_delete_conflict(db_prescription)
            if conflict:
                raise HTTPException(status_code=409, detail="Cannot delete Prescription " + str(item_id) + ": " + conflict)
            database.delete(db_prescription)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Prescription entities"
    }

@router.put("/prescription/{prescription_id}/", response_model=None, tags=["Prescription"])
async def update_prescription(prescription_id: int, prescription_data: PrescriptionCreate, database: Session = Depends(get_db)) -> Prescription:
    db_prescription = database.query(Prescription).filter(Prescription.id == prescription_id).first()
    if db_prescription is None:
        raise HTTPException(status_code=404, detail="Prescription not found")

    setattr(db_prescription, 'dosage', prescription_data.dosage)
    setattr(db_prescription, 'instructions', prescription_data.instructions)
    setattr(db_prescription, 'medication', prescription_data.medication)
    if prescription_data.appointment is not None:
        related_appointment = database.query(Appointment).filter(Appointment.id == prescription_data.appointment).first()
        if not related_appointment:
            raise HTTPException(status_code=400, detail="Appointment not found")
        setattr(db_prescription, 'appointment_id', prescription_data.appointment)
    database.commit()
    database.refresh(db_prescription)

    return db_prescription


def prescription_delete_conflict(db_prescription, deleting=None, wholes=()):
    """Why this Prescription cannot be deleted (None when it can): a related record
    would be left without a link it requires. Covers the parts deleted with it;
    ``deleting`` holds every record of the delete, since none of them can block it,
    and ``wholes`` the records on the way down to this part."""
    if deleting is None:
        state = sa_inspect(db_prescription)
        deleting = [db_prescription] + [item[0] for item in state.mapper.cascade_iterator("delete", state)]
    return None


@router.delete("/prescription/{prescription_id}/", response_model=None, tags=["Prescription"])
async def delete_prescription(prescription_id: int, database: Session = Depends(get_db)):
    db_prescription = database.query(Prescription).filter(Prescription.id == prescription_id).first()
    if db_prescription is None:
        raise HTTPException(status_code=404, detail="Prescription not found")
    conflict = prescription_delete_conflict(db_prescription)
    if conflict:
        raise HTTPException(status_code=409, detail="Cannot delete Prescription " + str(prescription_id) + ": " + conflict)
    # Snapshot the columns before deleting: cascading the association-class
    # links loads relationship collections whose back-references would make
    # the JSON encoder recurse endlessly on the live object.
    deleted_prescription = {
        attr.key: getattr(db_prescription, attr.key)
        for attr in db_prescription.__mapper__.column_attrs
    }
    database.delete(db_prescription)
    database.commit()
    return deleted_prescription



