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
from appointment_rules import doctor_reassign_conflict

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/doctor/", response_model=None, tags=["Doctor"])
def get_all_doctor(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Doctor)
        doctor_list = query.all()

        # Serialize with relationships included
        result = []
        for db_doctor in doctor_list:
            item_dict = db_doctor.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)

            # Add many-to-many and one-to-many relationship objects (full details)
            related_staff_list = database.query(Staff).join(doctors, Staff.id == doctors.c["managedByStaff_1"]).filter(doctors.c["doctors"] == db_doctor.id).all()
            item_dict['managedByStaff_1'] = []
            for related_staff_obj in related_staff_list:
                related_staff_dict = related_staff_obj.__dict__.copy()
                related_staff_dict.pop('_sa_instance_state', None)
                item_dict['managedByStaff_1'].append(related_staff_dict)
            related_appointment_list = database.query(Appointment).filter(Appointment.doctor_id == db_doctor.id).all()
            item_dict['appointments_1'] = []
            for related_appointment_obj in related_appointment_list:
                related_appointment_dict = related_appointment_obj.__dict__.copy()
                related_appointment_dict.pop('_sa_instance_state', None)
                item_dict['appointments_1'].append(related_appointment_dict)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Doctor).all()


@router.get("/doctor/count/", response_model=None, tags=["Doctor"])
def get_count_doctor(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Doctor entities"""
    count = database.query(Doctor).count()
    return {"count": count}


@router.get("/doctor/paginated/", response_model=None, tags=["Doctor"])
def get_paginated_doctor(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Doctor entities"""
    total = database.query(Doctor).count()
    doctor_list = database.query(Doctor).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": doctor_list
        }

    result = []
    for db_doctor in doctor_list:
        related_staff_ids = database.query(doctors.c["managedByStaff_1"]).filter(doctors.c["doctors"] == db_doctor.id).all()
        appointments_1_ids = database.query(Appointment.id).filter(Appointment.doctor_id == db_doctor.id).all()
        item_data = {
            "doctor": db_doctor,
            "staff_ids": [x[0] for x in related_staff_ids],
            "appointments_1_ids": [x[0] for x in appointments_1_ids]        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }
@router.get("/doctor/search/", response_model=None, tags=["Doctor"])
def search_doctor(
    email: str = None,
    name: str = None,
    specialty: str = None,
    database: Session = Depends(get_db)
) -> list:
    """Search Doctor entities by attributes"""
    query = database.query(Doctor)

    if email is not None:
        query = query.filter(Doctor.email.ilike(f"%{email}%"))
    if name is not None:
        query = query.filter(Doctor.name.ilike(f"%{name}%"))
    if specialty is not None:
        query = query.filter(Doctor.specialty.ilike(f"%{specialty}%"))

    results = query.all()
    return results


@router.get("/doctor/{doctor_id}/", response_model=None, tags=["Doctor"])
async def get_doctor(doctor_id: int, database: Session = Depends(get_db)) -> Doctor:
    db_doctor = database.query(Doctor).filter(Doctor.id == doctor_id).first()
    if db_doctor is None:
        raise HTTPException(status_code=404, detail="Doctor not found")

    related_staff_ids = database.query(doctors.c["managedByStaff_1"]).filter(doctors.c["doctors"] == db_doctor.id).all()
    appointments_1_ids = database.query(Appointment.id).filter(Appointment.doctor_id == db_doctor.id).all()
    response_data = {
        "doctor": db_doctor,
        "staff_ids": [x[0] for x in related_staff_ids],
        "appointments_1_ids": [x[0] for x in appointments_1_ids]}
    return response_data



@router.post("/doctor/", response_model=None, tags=["Doctor"])
async def create_doctor(doctor_data: DoctorCreate, database: Session = Depends(get_db)) -> Doctor:

    if doctor_data.managedByStaff_1:
        for id in doctor_data.managedByStaff_1:
            # Entity already validated before creation
            related_staff = database.query(Staff).filter(Staff.id == id).first()
            if not related_staff:
                raise HTTPException(status_code=404, detail=f"Staff with ID {id} not found")

    db_doctor = Doctor(
        email=doctor_data.email or "",        name=doctor_data.name,        specialty=doctor_data.specialty        )

    database.add(db_doctor)
    database.flush()
    database.refresh(db_doctor)

    if doctor_data.appointments_1:
        # Validate that all Appointment IDs exist
        related_appointments = []
        for related_appointment_id in doctor_data.appointments_1:
            related_appointment = database.query(Appointment).filter(Appointment.id == related_appointment_id).first()
            if not related_appointment:
                raise HTTPException(status_code=400, detail=f"Appointment with id {related_appointment_id} not found")
            related_appointments.append(related_appointment)

        # Reassignment must not create overlapping appointments for this doctor.
        overlap = doctor_reassign_conflict(database, db_doctor.id, related_appointments)
        if overlap:
            raise HTTPException(status_code=400, detail=overlap)

        # Update the related entities with the new foreign key
        database.query(Appointment).filter(Appointment.id.in_(doctor_data.appointments_1)).update(
            {Appointment.doctor_id: db_doctor.id}, synchronize_session=False
        )
        database.flush()


    if doctor_data.managedByStaff_1:
        for id in doctor_data.managedByStaff_1:
            # Entity already validated before creation
            related_staff = database.query(Staff).filter(Staff.id == id).first()
            # Create the association
            association = doctors.insert().values(doctors=db_doctor.id, managedByStaff_1=related_staff.id)
            database.execute(association)
            database.flush()


    related_staff_ids = database.query(doctors.c["managedByStaff_1"]).filter(doctors.c["doctors"] == db_doctor.id).all()
    appointments_1_ids = database.query(Appointment.id).filter(Appointment.doctor_id == db_doctor.id).all()
    response_data = {
        "doctor": db_doctor,
        "staff_ids": [x[0] for x in related_staff_ids],
        "appointments_1_ids": [x[0] for x in appointments_1_ids]    }
    database.commit()
    database.refresh(db_doctor)
    return response_data


@router.post("/doctor/bulk/", response_model=None, tags=["Doctor"])
async def bulk_create_doctor(items: list[DoctorCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Doctor entities at once"""
    if any(getattr(item, field, None) for item in items for field in ['managedByStaff_1', 'appointments_1']):
        raise HTTPException(status_code=422, detail="Bulk creation of Doctor with relationships is not supported; use POST /doctor/ to validate and persist its relationships")
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_doctor = Doctor(
                email=item_data.email or "",                name=item_data.name,                specialty=item_data.specialty            )
            database.add(db_doctor)
            database.flush()  # Get ID without committing
            created_items.append(db_doctor.id)
        except ValueError as e:
            errors.append({"index": idx, "error": str(e)})
        except IntegrityError as e:
            # The driver's text goes to the log; a failed flush ends the session's work.
            logger.error("Bulk creation of Doctor failed at item %s: %s", idx, e)
            errors.append({"index": idx, "error": integrity_error_detail(e)})
            break

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Doctor entities"
    }


@router.delete("/doctor/bulk/", response_model=None, tags=["Doctor"])
async def bulk_delete_doctor(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Doctor entities at once"""
    # Aggregate deletion must account for every related lower bound. Until it
    # shares that validation, use the guarded individual delete endpoint.
    if ids:
        raise HTTPException(status_code=409, detail="Bulk deletion of Doctor can violate required relationships and is not supported; use the individual DELETE /doctor/ endpoint")
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_doctor = database.query(Doctor).filter(Doctor.id == item_id).first()
        if db_doctor:
            conflict = doctor_delete_conflict(db_doctor)
            if conflict:
                raise HTTPException(status_code=409, detail="Cannot delete Doctor " + str(item_id) + ": " + conflict)
            database.delete(db_doctor)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Doctor entities"
    }

@router.put("/doctor/{doctor_id}/", response_model=None, tags=["Doctor"])
async def update_doctor(doctor_id: int, doctor_data: DoctorCreate, database: Session = Depends(get_db)) -> Doctor:
    db_doctor = database.query(Doctor).filter(Doctor.id == doctor_id).first()
    if db_doctor is None:
        raise HTTPException(status_code=404, detail="Doctor not found")

    setattr(db_doctor, 'email', doctor_data.email or "")
    setattr(db_doctor, 'name', doctor_data.name)
    setattr(db_doctor, 'specialty', doctor_data.specialty)
    if doctor_data.appointments_1 is not None:
        requested_appointments_1 = set(doctor_data.appointments_1)
        current_appointments_1 = {
            getattr(item, 'id')
            for item in database.query(Appointment).filter(Appointment.doctor_id == db_doctor.id).all()
        }
        appointments_1_to_detach = current_appointments_1 - requested_appointments_1
        if appointments_1_to_detach:
            raise HTTPException(status_code=409, detail="Appointment " + ", ".join(str(item) for item in sorted(appointments_1_to_detach)) + " requires a doctor: reassign it instead of removing it")
        appointments_1_to_attach = requested_appointments_1 - current_appointments_1
        for related_appointment_id in appointments_1_to_attach:
            related_appointment = database.query(Appointment).filter(Appointment.id == related_appointment_id).first()
            if not related_appointment:
                raise HTTPException(status_code=400, detail="Appointment with id " + str(related_appointment_id) + " not found")
        if appointments_1_to_attach:
            # Reassignment must not create overlapping appointments for this doctor.
            overlap = doctor_reassign_conflict(
                database, db_doctor.id,
                database.query(Appointment).filter(Appointment.id.in_(appointments_1_to_attach)).all(),
            )
            if overlap:
                raise HTTPException(status_code=400, detail=overlap)
            database.query(Appointment).filter(Appointment.id.in_(appointments_1_to_attach)).update(
                {Appointment.doctor_id: db_doctor.id}, synchronize_session=False
            )
    if doctor_data.managedByStaff_1 is not None:
        existing_related_staff_ids = [assoc._mapping["managedByStaff_1"] for assoc in database.execute(
            doctors.select().where(doctors.c["doctors"] == db_doctor.id))]

        related_staffs_to_remove = set(existing_related_staff_ids) - set(doctor_data.managedByStaff_1)
        for related_staff_id in related_staffs_to_remove:
            association = doctors.delete().where(
                (doctors.c["doctors"] == db_doctor.id) & (doctors.c["managedByStaff_1"] == related_staff_id))
            database.execute(association)

        new_related_staff_ids = set(doctor_data.managedByStaff_1) - set(existing_related_staff_ids)
        for related_staff_id in new_related_staff_ids:
            related_staff = database.query(Staff).filter(Staff.id == related_staff_id).first()
            if related_staff is None:
                raise HTTPException(status_code=404, detail="Staff with ID " + str(related_staff_id) + " not found")
            association = doctors.insert().values(managedByStaff_1=related_staff.id, doctors=db_doctor.id)
            database.execute(association)
    database.commit()
    database.refresh(db_doctor)

    related_staff_ids = database.query(doctors.c["managedByStaff_1"]).filter(doctors.c["doctors"] == db_doctor.id).all()
    appointments_1_ids = database.query(Appointment.id).filter(Appointment.doctor_id == db_doctor.id).all()
    response_data = {
        "doctor": db_doctor,
        "staff_ids": [x[0] for x in related_staff_ids],
        "appointments_1_ids": [x[0] for x in appointments_1_ids]    }
    return response_data


def doctor_delete_conflict(db_doctor, deleting=None, wholes=()):
    """Why this Doctor cannot be deleted (None when it can): a related record
    would be left without a link it requires. Covers the parts deleted with it;
    ``deleting`` holds every record of the delete, since none of them can block it,
    and ``wholes`` the records on the way down to this part."""
    if deleting is None:
        state = sa_inspect(db_doctor)
        deleting = [db_doctor] + [item[0] for item in state.mapper.cascade_iterator("delete", state)]
    related_appointments_1 = db_doctor.appointments_1
    for related in (list(related_appointments_1) if isinstance(related_appointments_1, list) else [item for item in [related_appointments_1] if item is not None]):
        remaining = 0
        if related not in deleting and remaining < 1:
            return "Appointment " + str(getattr(related, 'id')) + " requires at least 1 doctor"
    return None


@router.delete("/doctor/{doctor_id}/", response_model=None, tags=["Doctor"])
async def delete_doctor(doctor_id: int, database: Session = Depends(get_db)):
    db_doctor = database.query(Doctor).filter(Doctor.id == doctor_id).first()
    if db_doctor is None:
        raise HTTPException(status_code=404, detail="Doctor not found")
    conflict = doctor_delete_conflict(db_doctor)
    if conflict:
        raise HTTPException(status_code=409, detail="Cannot delete Doctor " + str(doctor_id) + ": " + conflict)
    # Snapshot the columns before deleting: cascading the association-class
    # links loads relationship collections whose back-references would make
    # the JSON encoder recurse endlessly on the live object.
    deleted_doctor = {
        attr.key: getattr(db_doctor, attr.key)
        for attr in db_doctor.__mapper__.column_attrs
    }
    database.delete(db_doctor)
    database.commit()
    return deleted_doctor

@router.post("/doctor/{doctor_id}/managedByStaff_1/{staff_id}/", response_model=None, tags=["Doctor Relationships"])
async def add_managedByStaff_1_to_doctor(doctor_id: int, staff_id: int, database: Session = Depends(get_db)):
    """Add a Staff to this Doctor's managedByStaff_1 relationship"""
    db_doctor = database.query(Doctor).filter(Doctor.id == doctor_id).first()
    if db_doctor is None:
        raise HTTPException(status_code=404, detail="Doctor not found")

    related_staff = database.query(Staff).filter(Staff.id == staff_id).first()
    if related_staff is None:
        raise HTTPException(status_code=404, detail="Staff not found")

    # Check if relationship already exists
    existing = database.query(doctors).filter(
        (doctors.c["doctors"] == doctor_id) &
        (doctors.c["managedByStaff_1"] == staff_id)
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Relationship already exists")

    # Create the association
    association = doctors.insert().values(doctors=doctor_id, managedByStaff_1=staff_id)
    database.execute(association)
    database.commit()

    return {"message": "Staff added to managedByStaff_1 successfully"}


@router.delete("/doctor/{doctor_id}/managedByStaff_1/{staff_id}/", response_model=None, tags=["Doctor Relationships"])
async def remove_managedByStaff_1_from_doctor(doctor_id: int, staff_id: int, database: Session = Depends(get_db)):
    """Remove a Staff from this Doctor's managedByStaff_1 relationship"""
    db_doctor = database.query(Doctor).filter(Doctor.id == doctor_id).first()
    if db_doctor is None:
        raise HTTPException(status_code=404, detail="Doctor not found")

    # Check if relationship exists
    existing = database.query(doctors).filter(
        (doctors.c["doctors"] == doctor_id) &
        (doctors.c["managedByStaff_1"] == staff_id)
    ).first()

    if not existing:
        raise HTTPException(status_code=404, detail="Relationship not found")


    # Delete the association
    association = doctors.delete().where(
        (doctors.c["doctors"] == doctor_id) &
        (doctors.c["managedByStaff_1"] == staff_id)
    )
    database.execute(association)
    database.commit()

    return {"message": "Staff removed from managedByStaff_1 successfully"}


@router.get("/doctor/{doctor_id}/managedByStaff_1/", response_model=None, tags=["Doctor Relationships"])
async def get_managedByStaff_1_of_doctor(doctor_id: int, database: Session = Depends(get_db)):
    """Get all Staff entities related to this Doctor through managedByStaff_1"""
    db_doctor = database.query(Doctor).filter(Doctor.id == doctor_id).first()
    if db_doctor is None:
        raise HTTPException(status_code=404, detail="Doctor not found")

    related_staff_ids = database.query(doctors.c["managedByStaff_1"]).filter(doctors.c["doctors"] == doctor_id).all()
    related_staff_list = database.query(Staff).filter(Staff.id.in_([id[0] for id in related_staff_ids])).all()

    return {
        "doctor_id": doctor_id,
        "managedByStaff_1_count": len(related_staff_list),
        "managedByStaff_1": related_staff_list
    }


@router.get("/doctor/{doctor_id}/appointments_1/", response_model=None, tags=["Doctor Relationships"])
async def get_appointments_1_of_doctor(doctor_id: int, database: Session = Depends(get_db)):
    """Get all Appointment entities related to this Doctor through appointments_1"""
    db_doctor = database.query(Doctor).filter(Doctor.id == doctor_id).first()
    if db_doctor is None:
        raise HTTPException(status_code=404, detail="Doctor not found")

    appointments_1_list = database.query(Appointment).filter(Appointment.doctor_id == doctor_id).all()

    return {
        "doctor_id": doctor_id,
        "appointments_1_count": len(appointments_1_list),
        "appointments_1": appointments_1_list
    }


