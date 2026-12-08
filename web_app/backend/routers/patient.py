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


@router.get("/patient/", response_model=None, tags=["Patient"])
def get_all_patient(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Patient)
        patient_list = query.all()

        # Serialize with relationships included
        result = []
        for db_patient in patient_list:
            item_dict = db_patient.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)

            # Add many-to-many and one-to-many relationship objects (full details)
            related_staff_list = database.query(Staff).join(patients, Staff.id == patients.c["managedByStaff"]).filter(patients.c["patients"] == db_patient.id).all()
            item_dict['managedByStaff'] = []
            for related_staff_obj in related_staff_list:
                related_staff_dict = related_staff_obj.__dict__.copy()
                related_staff_dict.pop('_sa_instance_state', None)
                item_dict['managedByStaff'].append(related_staff_dict)
            related_appointment_list = database.query(Appointment).filter(Appointment.patient_id == db_patient.id).all()
            item_dict['appointments'] = []
            for related_appointment_obj in related_appointment_list:
                related_appointment_dict = related_appointment_obj.__dict__.copy()
                related_appointment_dict.pop('_sa_instance_state', None)
                item_dict['appointments'].append(related_appointment_dict)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Patient).all()


@router.get("/patient/count/", response_model=None, tags=["Patient"])
def get_count_patient(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Patient entities"""
    count = database.query(Patient).count()
    return {"count": count}


@router.get("/patient/paginated/", response_model=None, tags=["Patient"])
def get_paginated_patient(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Patient entities"""
    total = database.query(Patient).count()
    patient_list = database.query(Patient).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": patient_list
        }

    result = []
    for db_patient in patient_list:
        related_staff_ids = database.query(patients.c["managedByStaff"]).filter(patients.c["patients"] == db_patient.id).all()
        appointments_ids = database.query(Appointment.id).filter(Appointment.patient_id == db_patient.id).all()
        item_data = {
            "patient": db_patient,
            "staff_ids": [x[0] for x in related_staff_ids],
            "appointments_ids": [x[0] for x in appointments_ids]        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }
@router.get("/patient/search/", response_model=None, tags=["Patient"])
def search_patient(
    email: str = None,
    name: str = None,
    phone: str = None,
    database: Session = Depends(get_db)
) -> list:
    """Search Patient entities by attributes"""
    query = database.query(Patient)

    if email is not None:
        query = query.filter(Patient.email.ilike(f"%{email}%"))
    if name is not None:
        query = query.filter(Patient.name.ilike(f"%{name}%"))
    if phone is not None:
        query = query.filter(Patient.phone.ilike(f"%{phone}%"))

    results = query.all()
    return results


@router.get("/patient/{patient_id}/", response_model=None, tags=["Patient"])
async def get_patient(patient_id: int, database: Session = Depends(get_db)) -> Patient:
    db_patient = database.query(Patient).filter(Patient.id == patient_id).first()
    if db_patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")

    related_staff_ids = database.query(patients.c["managedByStaff"]).filter(patients.c["patients"] == db_patient.id).all()
    appointments_ids = database.query(Appointment.id).filter(Appointment.patient_id == db_patient.id).all()
    response_data = {
        "patient": db_patient,
        "staff_ids": [x[0] for x in related_staff_ids],
        "appointments_ids": [x[0] for x in appointments_ids]}
    return response_data



@router.post("/patient/", response_model=None, tags=["Patient"])
async def create_patient(patient_data: PatientCreate, database: Session = Depends(get_db)) -> Patient:

    if patient_data.managedByStaff:
        for id in patient_data.managedByStaff:
            # Entity already validated before creation
            related_staff = database.query(Staff).filter(Staff.id == id).first()
            if not related_staff:
                raise HTTPException(status_code=404, detail=f"Staff with ID {id} not found")

    db_patient = Patient(
        email=patient_data.email,        name=patient_data.name,        phone=patient_data.phone,        birthDate=patient_data.birthDate        )

    database.add(db_patient)
    database.flush()
    database.refresh(db_patient)

    if patient_data.appointments:
        # Validate that all Appointment IDs exist
        for related_appointment_id in patient_data.appointments:
            related_appointment = database.query(Appointment).filter(Appointment.id == related_appointment_id).first()
            if not related_appointment:
                raise HTTPException(status_code=400, detail=f"Appointment with id {related_appointment_id} not found")

        # Update the related entities with the new foreign key
        database.query(Appointment).filter(Appointment.id.in_(patient_data.appointments)).update(
            {Appointment.patient_id: db_patient.id}, synchronize_session=False
        )
        database.flush()


    if patient_data.managedByStaff:
        for id in patient_data.managedByStaff:
            # Entity already validated before creation
            related_staff = database.query(Staff).filter(Staff.id == id).first()
            # Create the association
            association = patients.insert().values(patients=db_patient.id, managedByStaff=related_staff.id)
            database.execute(association)
            database.flush()


    related_staff_ids = database.query(patients.c["managedByStaff"]).filter(patients.c["patients"] == db_patient.id).all()
    appointments_ids = database.query(Appointment.id).filter(Appointment.patient_id == db_patient.id).all()
    response_data = {
        "patient": db_patient,
        "staff_ids": [x[0] for x in related_staff_ids],
        "appointments_ids": [x[0] for x in appointments_ids]    }
    database.commit()
    database.refresh(db_patient)
    return response_data


@router.post("/patient/bulk/", response_model=None, tags=["Patient"])
async def bulk_create_patient(items: list[PatientCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Patient entities at once"""
    if any(getattr(item, field, None) for item in items for field in ['managedByStaff', 'appointments']):
        raise HTTPException(status_code=422, detail="Bulk creation of Patient with relationships is not supported; use POST /patient/ to validate and persist its relationships")
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_patient = Patient(
                email=item_data.email,                name=item_data.name,                phone=item_data.phone,                birthDate=item_data.birthDate            )
            database.add(db_patient)
            database.flush()  # Get ID without committing
            created_items.append(db_patient.id)
        except ValueError as e:
            errors.append({"index": idx, "error": str(e)})
        except IntegrityError as e:
            # The driver's text goes to the log; a failed flush ends the session's work.
            logger.error("Bulk creation of Patient failed at item %s: %s", idx, e)
            errors.append({"index": idx, "error": integrity_error_detail(e)})
            break

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Patient entities"
    }


@router.delete("/patient/bulk/", response_model=None, tags=["Patient"])
async def bulk_delete_patient(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Patient entities at once"""
    # Aggregate deletion must account for every related lower bound. Until it
    # shares that validation, use the guarded individual delete endpoint.
    if ids:
        raise HTTPException(status_code=409, detail="Bulk deletion of Patient can violate required relationships and is not supported; use the individual DELETE /patient/ endpoint")
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_patient = database.query(Patient).filter(Patient.id == item_id).first()
        if db_patient:
            conflict = patient_delete_conflict(db_patient)
            if conflict:
                raise HTTPException(status_code=409, detail="Cannot delete Patient " + str(item_id) + ": " + conflict)
            database.delete(db_patient)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Patient entities"
    }

@router.put("/patient/{patient_id}/", response_model=None, tags=["Patient"])
async def update_patient(patient_id: int, patient_data: PatientCreate, database: Session = Depends(get_db)) -> Patient:
    db_patient = database.query(Patient).filter(Patient.id == patient_id).first()
    if db_patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")

    setattr(db_patient, 'email', patient_data.email)
    setattr(db_patient, 'name', patient_data.name)
    setattr(db_patient, 'phone', patient_data.phone)
    setattr(db_patient, 'birthDate', patient_data.birthDate)
    if patient_data.appointments is not None:
        requested_appointments = set(patient_data.appointments)
        current_appointments = {
            getattr(item, 'id')
            for item in database.query(Appointment).filter(Appointment.patient_id == db_patient.id).all()
        }
        appointments_to_detach = current_appointments - requested_appointments
        if appointments_to_detach:
            raise HTTPException(status_code=409, detail="Appointment " + ", ".join(str(item) for item in sorted(appointments_to_detach)) + " requires a patient: reassign it instead of removing it")
        appointments_to_attach = requested_appointments - current_appointments
        for related_appointment_id in appointments_to_attach:
            related_appointment = database.query(Appointment).filter(Appointment.id == related_appointment_id).first()
            if not related_appointment:
                raise HTTPException(status_code=400, detail="Appointment with id " + str(related_appointment_id) + " not found")
        if appointments_to_attach:
            database.query(Appointment).filter(Appointment.id.in_(appointments_to_attach)).update(
                {Appointment.patient_id: db_patient.id}, synchronize_session=False
            )
    if patient_data.managedByStaff is not None:
        existing_related_staff_ids = [assoc._mapping["managedByStaff"] for assoc in database.execute(
            patients.select().where(patients.c["patients"] == db_patient.id))]

        related_staffs_to_remove = set(existing_related_staff_ids) - set(patient_data.managedByStaff)
        for related_staff_id in related_staffs_to_remove:
            association = patients.delete().where(
                (patients.c["patients"] == db_patient.id) & (patients.c["managedByStaff"] == related_staff_id))
            database.execute(association)

        new_related_staff_ids = set(patient_data.managedByStaff) - set(existing_related_staff_ids)
        for related_staff_id in new_related_staff_ids:
            related_staff = database.query(Staff).filter(Staff.id == related_staff_id).first()
            if related_staff is None:
                raise HTTPException(status_code=404, detail="Staff with ID " + str(related_staff_id) + " not found")
            association = patients.insert().values(managedByStaff=related_staff.id, patients=db_patient.id)
            database.execute(association)
    database.commit()
    database.refresh(db_patient)

    related_staff_ids = database.query(patients.c["managedByStaff"]).filter(patients.c["patients"] == db_patient.id).all()
    appointments_ids = database.query(Appointment.id).filter(Appointment.patient_id == db_patient.id).all()
    response_data = {
        "patient": db_patient,
        "staff_ids": [x[0] for x in related_staff_ids],
        "appointments_ids": [x[0] for x in appointments_ids]    }
    return response_data


def patient_delete_conflict(db_patient, deleting=None, wholes=()):
    """Why this Patient cannot be deleted (None when it can): a related record
    would be left without a link it requires. Covers the parts deleted with it;
    ``deleting`` holds every record of the delete, since none of them can block it,
    and ``wholes`` the records on the way down to this part."""
    if deleting is None:
        state = sa_inspect(db_patient)
        deleting = [db_patient] + [item[0] for item in state.mapper.cascade_iterator("delete", state)]
    related_appointments = db_patient.appointments
    for related in (list(related_appointments) if isinstance(related_appointments, list) else [item for item in [related_appointments] if item is not None]):
        remaining = 0
        if related not in deleting and remaining < 1:
            return "Appointment " + str(getattr(related, 'id')) + " requires at least 1 patient"
    return None


@router.delete("/patient/{patient_id}/", response_model=None, tags=["Patient"])
async def delete_patient(patient_id: int, database: Session = Depends(get_db)):
    db_patient = database.query(Patient).filter(Patient.id == patient_id).first()
    if db_patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    conflict = patient_delete_conflict(db_patient)
    if conflict:
        raise HTTPException(status_code=409, detail="Cannot delete Patient " + str(patient_id) + ": " + conflict)
    # Snapshot the columns before deleting: cascading the association-class
    # links loads relationship collections whose back-references would make
    # the JSON encoder recurse endlessly on the live object.
    deleted_patient = {
        attr.key: getattr(db_patient, attr.key)
        for attr in db_patient.__mapper__.column_attrs
    }
    database.delete(db_patient)
    database.commit()
    return deleted_patient

@router.post("/patient/{patient_id}/managedByStaff/{staff_id}/", response_model=None, tags=["Patient Relationships"])
async def add_managedByStaff_to_patient(patient_id: int, staff_id: int, database: Session = Depends(get_db)):
    """Add a Staff to this Patient's managedByStaff relationship"""
    db_patient = database.query(Patient).filter(Patient.id == patient_id).first()
    if db_patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")

    related_staff = database.query(Staff).filter(Staff.id == staff_id).first()
    if related_staff is None:
        raise HTTPException(status_code=404, detail="Staff not found")

    # Check if relationship already exists
    existing = database.query(patients).filter(
        (patients.c["patients"] == patient_id) &
        (patients.c["managedByStaff"] == staff_id)
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Relationship already exists")

    # Create the association
    association = patients.insert().values(patients=patient_id, managedByStaff=staff_id)
    database.execute(association)
    database.commit()

    return {"message": "Staff added to managedByStaff successfully"}


@router.delete("/patient/{patient_id}/managedByStaff/{staff_id}/", response_model=None, tags=["Patient Relationships"])
async def remove_managedByStaff_from_patient(patient_id: int, staff_id: int, database: Session = Depends(get_db)):
    """Remove a Staff from this Patient's managedByStaff relationship"""
    db_patient = database.query(Patient).filter(Patient.id == patient_id).first()
    if db_patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")

    # Check if relationship exists
    existing = database.query(patients).filter(
        (patients.c["patients"] == patient_id) &
        (patients.c["managedByStaff"] == staff_id)
    ).first()

    if not existing:
        raise HTTPException(status_code=404, detail="Relationship not found")


    # Delete the association
    association = patients.delete().where(
        (patients.c["patients"] == patient_id) &
        (patients.c["managedByStaff"] == staff_id)
    )
    database.execute(association)
    database.commit()

    return {"message": "Staff removed from managedByStaff successfully"}


@router.get("/patient/{patient_id}/managedByStaff/", response_model=None, tags=["Patient Relationships"])
async def get_managedByStaff_of_patient(patient_id: int, database: Session = Depends(get_db)):
    """Get all Staff entities related to this Patient through managedByStaff"""
    db_patient = database.query(Patient).filter(Patient.id == patient_id).first()
    if db_patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")

    related_staff_ids = database.query(patients.c["managedByStaff"]).filter(patients.c["patients"] == patient_id).all()
    related_staff_list = database.query(Staff).filter(Staff.id.in_([id[0] for id in related_staff_ids])).all()

    return {
        "patient_id": patient_id,
        "managedByStaff_count": len(related_staff_list),
        "managedByStaff": related_staff_list
    }


@router.get("/patient/{patient_id}/appointments/", response_model=None, tags=["Patient Relationships"])
async def get_appointments_of_patient(patient_id: int, database: Session = Depends(get_db)):
    """Get all Appointment entities related to this Patient through appointments"""
    db_patient = database.query(Patient).filter(Patient.id == patient_id).first()
    if db_patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")

    appointments_list = database.query(Appointment).filter(Appointment.patient_id == patient_id).all()

    return {
        "patient_id": patient_id,
        "appointments_count": len(appointments_list),
        "appointments": appointments_list
    }


