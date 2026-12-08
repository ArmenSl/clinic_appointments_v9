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
from appointment_rules import doctor_overlap_conflict

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/appointment/", response_model=None, tags=["Appointment"])
def get_all_appointment(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Appointment)
        query = query.options(joinedload(Appointment.doctor))
        query = query.options(joinedload(Appointment.patient))
        appointment_list = query.all()

        # Serialize with relationships included
        result = []
        for db_appointment in appointment_list:
            item_dict = db_appointment.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)
            if db_appointment.doctor:
                related_obj = db_appointment.doctor
                related_dict = related_obj.__dict__.copy()
                related_dict.pop('_sa_instance_state', None)
                item_dict['doctor'] = related_dict
            else:
                item_dict['doctor'] = None
            if db_appointment.patient:
                related_obj = db_appointment.patient
                related_dict = related_obj.__dict__.copy()
                related_dict.pop('_sa_instance_state', None)
                item_dict['patient'] = related_dict
            else:
                item_dict['patient'] = None

            # Add many-to-many and one-to-many relationship objects (full details)
            related_staff_list = database.query(Staff).join(appointments_2, Staff.id == appointments_2.c["managedByStaff"]).filter(appointments_2.c["appointments_2"] == db_appointment.id).all()
            item_dict['managedByStaff'] = []
            for related_staff_obj in related_staff_list:
                related_staff_dict = related_staff_obj.__dict__.copy()
                related_staff_dict.pop('_sa_instance_state', None)
                item_dict['managedByStaff'].append(related_staff_dict)
            related_prescription_list = database.query(Prescription).filter(Prescription.appointment_id == db_appointment.id).all()
            item_dict['prescription'] = []
            for related_prescription_obj in related_prescription_list:
                related_prescription_dict = related_prescription_obj.__dict__.copy()
                related_prescription_dict.pop('_sa_instance_state', None)
                item_dict['prescription'].append(related_prescription_dict)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Appointment).all()


@router.get("/appointment/count/", response_model=None, tags=["Appointment"])
def get_count_appointment(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Appointment entities"""
    count = database.query(Appointment).count()
    return {"count": count}


@router.get("/appointment/paginated/", response_model=None, tags=["Appointment"])
def get_paginated_appointment(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Appointment entities"""
    total = database.query(Appointment).count()
    appointment_list = database.query(Appointment).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": appointment_list
        }

    result = []
    for db_appointment in appointment_list:
        related_staff_ids = database.query(appointments_2.c["managedByStaff"]).filter(appointments_2.c["appointments_2"] == db_appointment.id).all()
        prescription_ids = database.query(Prescription.id).filter(Prescription.appointment_id == db_appointment.id).all()
        item_data = {
            "appointment": db_appointment,
            "staff_ids": [x[0] for x in related_staff_ids],
            "prescription_ids": [x[0] for x in prescription_ids]        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }
@router.get("/appointment/search/", response_model=None, tags=["Appointment"])
def search_appointment(
    durationMinutes: int = None,
    reason: str = None,
    database: Session = Depends(get_db)
) -> list:
    """Search Appointment entities by attributes"""
    query = database.query(Appointment)

    if durationMinutes is not None:
        query = query.filter(Appointment.durationMinutes == durationMinutes)
    if reason is not None:
        query = query.filter(Appointment.reason.ilike(f"%{reason}%"))

    results = query.all()
    return results


@router.get("/appointment/{appointment_id}/", response_model=None, tags=["Appointment"])
async def get_appointment(appointment_id: int, database: Session = Depends(get_db)) -> Appointment:
    db_appointment = database.query(Appointment).filter(Appointment.id == appointment_id).first()
    if db_appointment is None:
        raise HTTPException(status_code=404, detail="Appointment not found")

    related_staff_ids = database.query(appointments_2.c["managedByStaff"]).filter(appointments_2.c["appointments_2"] == db_appointment.id).all()
    prescription_ids = database.query(Prescription.id).filter(Prescription.appointment_id == db_appointment.id).all()
    response_data = {
        "appointment": db_appointment,
        "staff_ids": [x[0] for x in related_staff_ids],
        "prescription_ids": [x[0] for x in prescription_ids]}
    return response_data



@router.post("/appointment/", response_model=None, tags=["Appointment"])
async def create_appointment(appointment_data: AppointmentCreate, database: Session = Depends(get_db)) -> Appointment:

    if appointment_data.doctor is not None:
        related_doctor = database.query(Doctor).filter(Doctor.id == appointment_data.doctor).first()
        if not related_doctor:
            raise HTTPException(status_code=400, detail="Doctor not found")
    else:
        raise HTTPException(status_code=400, detail="Doctor ID is required")
    if appointment_data.patient is not None:
        related_patient = database.query(Patient).filter(Patient.id == appointment_data.patient).first()
        if not related_patient:
            raise HTTPException(status_code=400, detail="Patient not found")
    else:
        raise HTTPException(status_code=400, detail="Patient ID is required")
    # A doctor cannot have two overlapping appointments (cancelled ones aside).
    overlap = doctor_overlap_conflict(
        database, appointment_data.doctor, appointment_data.startTime,
        appointment_data.durationMinutes, appointment_data.status,
    )
    if overlap:
        raise HTTPException(status_code=400, detail=overlap)
    if appointment_data.managedByStaff:
        for id in appointment_data.managedByStaff:
            # Entity already validated before creation
            related_staff = database.query(Staff).filter(Staff.id == id).first()
            if not related_staff:
                raise HTTPException(status_code=404, detail=f"Staff with ID {id} not found")

    db_appointment = Appointment(
        durationMinutes=appointment_data.durationMinutes,        reason=appointment_data.reason,        startTime=appointment_data.startTime,        status=appointment_data.status.name,        doctor_id=appointment_data.doctor,        patient_id=appointment_data.patient        )

    database.add(db_appointment)
    database.flush()
    database.refresh(db_appointment)

    if appointment_data.prescription:
        # Validate that all Prescription IDs exist
        for related_prescription_id in appointment_data.prescription:
            related_prescription = database.query(Prescription).filter(Prescription.id == related_prescription_id).first()
            if not related_prescription:
                raise HTTPException(status_code=400, detail=f"Prescription with id {related_prescription_id} not found")

        # Update the related entities with the new foreign key
        database.query(Prescription).filter(Prescription.id.in_(appointment_data.prescription)).update(
            {Prescription.appointment_id: db_appointment.id}, synchronize_session=False
        )
        database.flush()


    if appointment_data.managedByStaff:
        for id in appointment_data.managedByStaff:
            # Entity already validated before creation
            related_staff = database.query(Staff).filter(Staff.id == id).first()
            # Create the association
            association = appointments_2.insert().values(appointments_2=db_appointment.id, managedByStaff=related_staff.id)
            database.execute(association)
            database.flush()


    related_staff_ids = database.query(appointments_2.c["managedByStaff"]).filter(appointments_2.c["appointments_2"] == db_appointment.id).all()
    prescription_ids = database.query(Prescription.id).filter(Prescription.appointment_id == db_appointment.id).all()
    response_data = {
        "appointment": db_appointment,
        "staff_ids": [x[0] for x in related_staff_ids],
        "prescription_ids": [x[0] for x in prescription_ids]    }
    database.commit()
    database.refresh(db_appointment)
    return response_data


@router.post("/appointment/bulk/", response_model=None, tags=["Appointment"])
async def bulk_create_appointment(items: list[AppointmentCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Appointment entities at once"""
    if any(getattr(item, field, None) for item in items for field in ['managedByStaff', 'prescription']):
        raise HTTPException(status_code=422, detail="Bulk creation of Appointment with relationships is not supported; use POST /appointment/ to validate and persist its relationships")
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item
            if not item_data.doctor:
                raise ValueError("Doctor ID is required")
            if not item_data.patient:
                raise ValueError("Patient ID is required")
            # Every appointment must reference one existing doctor and patient
            if not database.query(Doctor).filter(Doctor.id == item_data.doctor).first():
                raise ValueError(f"Doctor with id {item_data.doctor} not found")
            if not database.query(Patient).filter(Patient.id == item_data.patient).first():
                raise ValueError(f"Patient with id {item_data.patient} not found")
            # Overlap rule also applies within the batch: earlier items are
            # already flushed, so the shared check sees them; any error below
            # rolls the whole batch back.
            overlap = doctor_overlap_conflict(
                database, item_data.doctor, item_data.startTime,
                item_data.durationMinutes, item_data.status,
            )
            if overlap:
                raise ValueError(overlap)

            db_appointment = Appointment(
                durationMinutes=item_data.durationMinutes,                reason=item_data.reason,                startTime=item_data.startTime,                status=item_data.status.name,                doctor_id=item_data.doctor,                patient_id=item_data.patient            )
            database.add(db_appointment)
            database.flush()  # Get ID without committing
            created_items.append(db_appointment.id)
        except ValueError as e:
            errors.append({"index": idx, "error": str(e)})
        except IntegrityError as e:
            # The driver's text goes to the log; a failed flush ends the session's work.
            logger.error("Bulk creation of Appointment failed at item %s: %s", idx, e)
            errors.append({"index": idx, "error": integrity_error_detail(e)})
            break

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Appointment entities"
    }


@router.delete("/appointment/bulk/", response_model=None, tags=["Appointment"])
async def bulk_delete_appointment(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Appointment entities at once"""
    # Aggregate deletion must account for every related lower bound. Until it
    # shares that validation, use the guarded individual delete endpoint.
    if ids:
        raise HTTPException(status_code=409, detail="Bulk deletion of Appointment can violate required relationships and is not supported; use the individual DELETE /appointment/ endpoint")
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_appointment = database.query(Appointment).filter(Appointment.id == item_id).first()
        if db_appointment:
            conflict = appointment_delete_conflict(db_appointment)
            if conflict:
                raise HTTPException(status_code=409, detail="Cannot delete Appointment " + str(item_id) + ": " + conflict)
            database.delete(db_appointment)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Appointment entities"
    }

@router.put("/appointment/{appointment_id}/", response_model=None, tags=["Appointment"])
async def update_appointment(appointment_id: int, appointment_data: AppointmentCreate, database: Session = Depends(get_db)) -> Appointment:
    db_appointment = database.query(Appointment).filter(Appointment.id == appointment_id).first()
    if db_appointment is None:
        raise HTTPException(status_code=404, detail="Appointment not found")

    # Overlap rule on every edit (time, duration, doctor, or status back from
    # CANCELLED); the record being edited is excluded from the check.
    target_doctor_id = appointment_data.doctor if appointment_data.doctor is not None else db_appointment.doctor_id
    overlap = doctor_overlap_conflict(
        database, target_doctor_id, appointment_data.startTime,
        appointment_data.durationMinutes, appointment_data.status,
        exclude_id=db_appointment.id,
    )
    if overlap:
        raise HTTPException(status_code=400, detail=overlap)

    setattr(db_appointment, 'durationMinutes', appointment_data.durationMinutes)
    setattr(db_appointment, 'reason', appointment_data.reason)
    setattr(db_appointment, 'startTime', appointment_data.startTime)
    setattr(db_appointment, 'status', appointment_data.status.name)
    if appointment_data.doctor is not None:
        related_doctor = database.query(Doctor).filter(Doctor.id == appointment_data.doctor).first()
        if not related_doctor:
            raise HTTPException(status_code=400, detail="Doctor not found")
        setattr(db_appointment, 'doctor_id', appointment_data.doctor)
    if appointment_data.patient is not None:
        related_patient = database.query(Patient).filter(Patient.id == appointment_data.patient).first()
        if not related_patient:
            raise HTTPException(status_code=400, detail="Patient not found")
        setattr(db_appointment, 'patient_id', appointment_data.patient)
    if appointment_data.prescription is not None:
        requested_prescription = set(appointment_data.prescription)
        current_prescription = {
            getattr(item, 'id')
            for item in database.query(Prescription).filter(Prescription.appointment_id == db_appointment.id).all()
        }
        prescription_to_detach = current_prescription - requested_prescription
        if prescription_to_detach:
            raise HTTPException(status_code=409, detail="Prescription " + ", ".join(str(item) for item in sorted(prescription_to_detach)) + " requires a appointment: reassign it instead of removing it")
        prescription_to_attach = requested_prescription - current_prescription
        for related_prescription_id in prescription_to_attach:
            related_prescription = database.query(Prescription).filter(Prescription.id == related_prescription_id).first()
            if not related_prescription:
                raise HTTPException(status_code=400, detail="Prescription with id " + str(related_prescription_id) + " not found")
        if prescription_to_attach:
            database.query(Prescription).filter(Prescription.id.in_(prescription_to_attach)).update(
                {Prescription.appointment_id: db_appointment.id}, synchronize_session=False
            )
    if appointment_data.managedByStaff is not None:
        existing_related_staff_ids = [assoc._mapping["managedByStaff"] for assoc in database.execute(
            appointments_2.select().where(appointments_2.c["appointments_2"] == db_appointment.id))]

        related_staffs_to_remove = set(existing_related_staff_ids) - set(appointment_data.managedByStaff)
        for related_staff_id in related_staffs_to_remove:
            association = appointments_2.delete().where(
                (appointments_2.c["appointments_2"] == db_appointment.id) & (appointments_2.c["managedByStaff"] == related_staff_id))
            database.execute(association)

        new_related_staff_ids = set(appointment_data.managedByStaff) - set(existing_related_staff_ids)
        for related_staff_id in new_related_staff_ids:
            related_staff = database.query(Staff).filter(Staff.id == related_staff_id).first()
            if related_staff is None:
                raise HTTPException(status_code=404, detail="Staff with ID " + str(related_staff_id) + " not found")
            association = appointments_2.insert().values(managedByStaff=related_staff.id, appointments_2=db_appointment.id)
            database.execute(association)
    database.commit()
    database.refresh(db_appointment)

    related_staff_ids = database.query(appointments_2.c["managedByStaff"]).filter(appointments_2.c["appointments_2"] == db_appointment.id).all()
    prescription_ids = database.query(Prescription.id).filter(Prescription.appointment_id == db_appointment.id).all()
    response_data = {
        "appointment": db_appointment,
        "staff_ids": [x[0] for x in related_staff_ids],
        "prescription_ids": [x[0] for x in prescription_ids]    }
    return response_data


def appointment_delete_conflict(db_appointment, deleting=None, wholes=()):
    """Why this Appointment cannot be deleted (None when it can): a related record
    would be left without a link it requires. Covers the parts deleted with it;
    ``deleting`` holds every record of the delete, since none of them can block it,
    and ``wholes`` the records on the way down to this part."""
    if deleting is None:
        state = sa_inspect(db_appointment)
        deleting = [db_appointment] + [item[0] for item in state.mapper.cascade_iterator("delete", state)]
    related_prescription = db_appointment.prescription
    for related in (list(related_prescription) if isinstance(related_prescription, list) else [item for item in [related_prescription] if item is not None]):
        remaining = 0
        if related not in deleting and remaining < 1:
            return "Prescription " + str(getattr(related, 'id')) + " requires at least 1 appointment"
    return None


@router.delete("/appointment/{appointment_id}/", response_model=None, tags=["Appointment"])
async def delete_appointment(appointment_id: int, database: Session = Depends(get_db)):
    db_appointment = database.query(Appointment).filter(Appointment.id == appointment_id).first()
    if db_appointment is None:
        raise HTTPException(status_code=404, detail="Appointment not found")
    conflict = appointment_delete_conflict(db_appointment)
    if conflict:
        raise HTTPException(status_code=409, detail="Cannot delete Appointment " + str(appointment_id) + ": " + conflict)
    # Snapshot the columns before deleting: cascading the association-class
    # links loads relationship collections whose back-references would make
    # the JSON encoder recurse endlessly on the live object.
    deleted_appointment = {
        attr.key: getattr(db_appointment, attr.key)
        for attr in db_appointment.__mapper__.column_attrs
    }
    database.delete(db_appointment)
    database.commit()
    return deleted_appointment

@router.post("/appointment/{appointment_id}/managedByStaff/{staff_id}/", response_model=None, tags=["Appointment Relationships"])
async def add_managedByStaff_to_appointment(appointment_id: int, staff_id: int, database: Session = Depends(get_db)):
    """Add a Staff to this Appointment's managedByStaff relationship"""
    db_appointment = database.query(Appointment).filter(Appointment.id == appointment_id).first()
    if db_appointment is None:
        raise HTTPException(status_code=404, detail="Appointment not found")

    related_staff = database.query(Staff).filter(Staff.id == staff_id).first()
    if related_staff is None:
        raise HTTPException(status_code=404, detail="Staff not found")

    # Check if relationship already exists
    existing = database.query(appointments_2).filter(
        (appointments_2.c["appointments_2"] == appointment_id) &
        (appointments_2.c["managedByStaff"] == staff_id)
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Relationship already exists")

    # Create the association
    association = appointments_2.insert().values(appointments_2=appointment_id, managedByStaff=staff_id)
    database.execute(association)
    database.commit()

    return {"message": "Staff added to managedByStaff successfully"}


@router.delete("/appointment/{appointment_id}/managedByStaff/{staff_id}/", response_model=None, tags=["Appointment Relationships"])
async def remove_managedByStaff_from_appointment(appointment_id: int, staff_id: int, database: Session = Depends(get_db)):
    """Remove a Staff from this Appointment's managedByStaff relationship"""
    db_appointment = database.query(Appointment).filter(Appointment.id == appointment_id).first()
    if db_appointment is None:
        raise HTTPException(status_code=404, detail="Appointment not found")

    # Check if relationship exists
    existing = database.query(appointments_2).filter(
        (appointments_2.c["appointments_2"] == appointment_id) &
        (appointments_2.c["managedByStaff"] == staff_id)
    ).first()

    if not existing:
        raise HTTPException(status_code=404, detail="Relationship not found")


    # Delete the association
    association = appointments_2.delete().where(
        (appointments_2.c["appointments_2"] == appointment_id) &
        (appointments_2.c["managedByStaff"] == staff_id)
    )
    database.execute(association)
    database.commit()

    return {"message": "Staff removed from managedByStaff successfully"}


@router.get("/appointment/{appointment_id}/managedByStaff/", response_model=None, tags=["Appointment Relationships"])
async def get_managedByStaff_of_appointment(appointment_id: int, database: Session = Depends(get_db)):
    """Get all Staff entities related to this Appointment through managedByStaff"""
    db_appointment = database.query(Appointment).filter(Appointment.id == appointment_id).first()
    if db_appointment is None:
        raise HTTPException(status_code=404, detail="Appointment not found")

    related_staff_ids = database.query(appointments_2.c["managedByStaff"]).filter(appointments_2.c["appointments_2"] == appointment_id).all()
    related_staff_list = database.query(Staff).filter(Staff.id.in_([id[0] for id in related_staff_ids])).all()

    return {
        "appointment_id": appointment_id,
        "managedByStaff_count": len(related_staff_list),
        "managedByStaff": related_staff_list
    }


@router.get("/appointment/{appointment_id}/prescription/", response_model=None, tags=["Appointment Relationships"])
async def get_prescription_of_appointment(appointment_id: int, database: Session = Depends(get_db)):
    """Get all Prescription entities related to this Appointment through prescription"""
    db_appointment = database.query(Appointment).filter(Appointment.id == appointment_id).first()
    if db_appointment is None:
        raise HTTPException(status_code=404, detail="Appointment not found")

    prescription_list = database.query(Prescription).filter(Prescription.appointment_id == appointment_id).all()

    return {
        "appointment_id": appointment_id,
        "prescription_count": len(prescription_list),
        "prescription": prescription_list
    }


