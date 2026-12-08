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


@router.get("/staff/", response_model=None, tags=["Staff"])
def get_all_staff(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Staff)
        staff_list = query.all()

        # Serialize with relationships included
        result = []
        for db_staff in staff_list:
            item_dict = db_staff.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)

            # Add many-to-many and one-to-many relationship objects (full details)
            related_appointment_list = database.query(Appointment).join(appointments_2, Appointment.id == appointments_2.c["appointments_2"]).filter(appointments_2.c["managedByStaff"] == db_staff.id).all()
            item_dict['appointments_2'] = []
            for related_appointment_obj in related_appointment_list:
                related_appointment_dict = related_appointment_obj.__dict__.copy()
                related_appointment_dict.pop('_sa_instance_state', None)
                item_dict['appointments_2'].append(related_appointment_dict)
            related_doctor_list = database.query(Doctor).join(doctors, Doctor.id == doctors.c["doctors"]).filter(doctors.c["managedByStaff_1"] == db_staff.id).all()
            item_dict['doctors'] = []
            for related_doctor_obj in related_doctor_list:
                related_doctor_dict = related_doctor_obj.__dict__.copy()
                related_doctor_dict.pop('_sa_instance_state', None)
                item_dict['doctors'].append(related_doctor_dict)
            related_patient_list = database.query(Patient).join(patients, Patient.id == patients.c["patients"]).filter(patients.c["managedByStaff"] == db_staff.id).all()
            item_dict['patients'] = []
            for related_patient_obj in related_patient_list:
                related_patient_dict = related_patient_obj.__dict__.copy()
                related_patient_dict.pop('_sa_instance_state', None)
                item_dict['patients'].append(related_patient_dict)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Staff).all()


@router.get("/staff/count/", response_model=None, tags=["Staff"])
def get_count_staff(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Staff entities"""
    count = database.query(Staff).count()
    return {"count": count}


@router.get("/staff/paginated/", response_model=None, tags=["Staff"])
def get_paginated_staff(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Staff entities"""
    total = database.query(Staff).count()
    staff_list = database.query(Staff).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": staff_list
        }

    result = []
    for db_staff in staff_list:
        related_appointment_ids = database.query(appointments_2.c["appointments_2"]).filter(appointments_2.c["managedByStaff"] == db_staff.id).all()
        related_doctor_ids = database.query(doctors.c["doctors"]).filter(doctors.c["managedByStaff_1"] == db_staff.id).all()
        related_patient_ids = database.query(patients.c["patients"]).filter(patients.c["managedByStaff"] == db_staff.id).all()
        item_data = {
            "staff": db_staff,
            "appointment_ids": [x[0] for x in related_appointment_ids],
            "doctor_ids": [x[0] for x in related_doctor_ids],
            "patient_ids": [x[0] for x in related_patient_ids],
        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }
@router.get("/staff/search/", response_model=None, tags=["Staff"])
def search_staff(
    email: str = None,
    name: str = None,
    phone: str = None,
    role: str = None,
    database: Session = Depends(get_db)
) -> list:
    """Search Staff entities by attributes"""
    query = database.query(Staff)

    if email is not None:
        query = query.filter(Staff.email.ilike(f"%{email}%"))
    if name is not None:
        query = query.filter(Staff.name.ilike(f"%{name}%"))
    if phone is not None:
        query = query.filter(Staff.phone.ilike(f"%{phone}%"))
    if role is not None:
        query = query.filter(Staff.role.ilike(f"%{role}%"))

    results = query.all()
    return results


@router.get("/staff/{staff_id}/", response_model=None, tags=["Staff"])
async def get_staff(staff_id: int, database: Session = Depends(get_db)) -> Staff:
    db_staff = database.query(Staff).filter(Staff.id == staff_id).first()
    if db_staff is None:
        raise HTTPException(status_code=404, detail="Staff not found")

    related_appointment_ids = database.query(appointments_2.c["appointments_2"]).filter(appointments_2.c["managedByStaff"] == db_staff.id).all()
    related_doctor_ids = database.query(doctors.c["doctors"]).filter(doctors.c["managedByStaff_1"] == db_staff.id).all()
    related_patient_ids = database.query(patients.c["patients"]).filter(patients.c["managedByStaff"] == db_staff.id).all()
    response_data = {
        "staff": db_staff,
        "appointment_ids": [x[0] for x in related_appointment_ids],
        "doctor_ids": [x[0] for x in related_doctor_ids],
        "patient_ids": [x[0] for x in related_patient_ids],
}
    return response_data



@router.post("/staff/", response_model=None, tags=["Staff"])
async def create_staff(staff_data: StaffCreate, database: Session = Depends(get_db)) -> Staff:

    if staff_data.appointments_2:
        for id in staff_data.appointments_2:
            # Entity already validated before creation
            related_appointment = database.query(Appointment).filter(Appointment.id == id).first()
            if not related_appointment:
                raise HTTPException(status_code=404, detail=f"Appointment with ID {id} not found")
    if staff_data.doctors:
        for id in staff_data.doctors:
            # Entity already validated before creation
            related_doctor = database.query(Doctor).filter(Doctor.id == id).first()
            if not related_doctor:
                raise HTTPException(status_code=404, detail=f"Doctor with ID {id} not found")
    if staff_data.patients:
        for id in staff_data.patients:
            # Entity already validated before creation
            related_patient = database.query(Patient).filter(Patient.id == id).first()
            if not related_patient:
                raise HTTPException(status_code=404, detail=f"Patient with ID {id} not found")

    db_staff = Staff(
        email=staff_data.email,        name=staff_data.name,        phone=staff_data.phone,        role=staff_data.role        )

    database.add(db_staff)
    database.flush()
    database.refresh(db_staff)



    if staff_data.appointments_2:
        for id in staff_data.appointments_2:
            # Entity already validated before creation
            related_appointment = database.query(Appointment).filter(Appointment.id == id).first()
            # Create the association
            association = appointments_2.insert().values(managedByStaff=db_staff.id, appointments_2=related_appointment.id)
            database.execute(association)
            database.flush()
    if staff_data.doctors:
        for id in staff_data.doctors:
            # Entity already validated before creation
            related_doctor = database.query(Doctor).filter(Doctor.id == id).first()
            # Create the association
            association = doctors.insert().values(managedByStaff_1=db_staff.id, doctors=related_doctor.id)
            database.execute(association)
            database.flush()
    if staff_data.patients:
        for id in staff_data.patients:
            # Entity already validated before creation
            related_patient = database.query(Patient).filter(Patient.id == id).first()
            # Create the association
            association = patients.insert().values(managedByStaff=db_staff.id, patients=related_patient.id)
            database.execute(association)
            database.flush()


    related_appointment_ids = database.query(appointments_2.c["appointments_2"]).filter(appointments_2.c["managedByStaff"] == db_staff.id).all()
    related_doctor_ids = database.query(doctors.c["doctors"]).filter(doctors.c["managedByStaff_1"] == db_staff.id).all()
    related_patient_ids = database.query(patients.c["patients"]).filter(patients.c["managedByStaff"] == db_staff.id).all()
    response_data = {
        "staff": db_staff,
        "appointment_ids": [x[0] for x in related_appointment_ids],
        "doctor_ids": [x[0] for x in related_doctor_ids],
        "patient_ids": [x[0] for x in related_patient_ids],
    }
    database.commit()
    database.refresh(db_staff)
    return response_data


@router.post("/staff/bulk/", response_model=None, tags=["Staff"])
async def bulk_create_staff(items: list[StaffCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Staff entities at once"""
    if any(getattr(item, field, None) for item in items for field in ['appointments_2', 'doctors', 'patients']):
        raise HTTPException(status_code=422, detail="Bulk creation of Staff with relationships is not supported; use POST /staff/ to validate and persist its relationships")
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_staff = Staff(
                email=item_data.email,                name=item_data.name,                phone=item_data.phone,                role=item_data.role            )
            database.add(db_staff)
            database.flush()  # Get ID without committing
            created_items.append(db_staff.id)
        except ValueError as e:
            errors.append({"index": idx, "error": str(e)})
        except IntegrityError as e:
            # The driver's text goes to the log; a failed flush ends the session's work.
            logger.error("Bulk creation of Staff failed at item %s: %s", idx, e)
            errors.append({"index": idx, "error": integrity_error_detail(e)})
            break

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Staff entities"
    }


@router.delete("/staff/bulk/", response_model=None, tags=["Staff"])
async def bulk_delete_staff(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Staff entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_staff = database.query(Staff).filter(Staff.id == item_id).first()
        if db_staff:
            conflict = staff_delete_conflict(db_staff)
            if conflict:
                raise HTTPException(status_code=409, detail="Cannot delete Staff " + str(item_id) + ": " + conflict)
            database.delete(db_staff)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Staff entities"
    }

@router.put("/staff/{staff_id}/", response_model=None, tags=["Staff"])
async def update_staff(staff_id: int, staff_data: StaffCreate, database: Session = Depends(get_db)) -> Staff:
    db_staff = database.query(Staff).filter(Staff.id == staff_id).first()
    if db_staff is None:
        raise HTTPException(status_code=404, detail="Staff not found")

    setattr(db_staff, 'email', staff_data.email)
    setattr(db_staff, 'name', staff_data.name)
    setattr(db_staff, 'phone', staff_data.phone)
    setattr(db_staff, 'role', staff_data.role)
    if staff_data.appointments_2 is not None:
        existing_related_appointment_ids = [assoc._mapping["appointments_2"] for assoc in database.execute(
            appointments_2.select().where(appointments_2.c["managedByStaff"] == db_staff.id))]

        related_appointments_to_remove = set(existing_related_appointment_ids) - set(staff_data.appointments_2)
        for related_appointment_id in related_appointments_to_remove:
            association = appointments_2.delete().where(
                (appointments_2.c["managedByStaff"] == db_staff.id) & (appointments_2.c["appointments_2"] == related_appointment_id))
            database.execute(association)

        new_related_appointment_ids = set(staff_data.appointments_2) - set(existing_related_appointment_ids)
        for related_appointment_id in new_related_appointment_ids:
            related_appointment = database.query(Appointment).filter(Appointment.id == related_appointment_id).first()
            if related_appointment is None:
                raise HTTPException(status_code=404, detail="Appointment with ID " + str(related_appointment_id) + " not found")
            association = appointments_2.insert().values(appointments_2=related_appointment.id, managedByStaff=db_staff.id)
            database.execute(association)
    if staff_data.doctors is not None:
        existing_related_doctor_ids = [assoc._mapping["doctors"] for assoc in database.execute(
            doctors.select().where(doctors.c["managedByStaff_1"] == db_staff.id))]

        related_doctors_to_remove = set(existing_related_doctor_ids) - set(staff_data.doctors)
        for related_doctor_id in related_doctors_to_remove:
            association = doctors.delete().where(
                (doctors.c["managedByStaff_1"] == db_staff.id) & (doctors.c["doctors"] == related_doctor_id))
            database.execute(association)

        new_related_doctor_ids = set(staff_data.doctors) - set(existing_related_doctor_ids)
        for related_doctor_id in new_related_doctor_ids:
            related_doctor = database.query(Doctor).filter(Doctor.id == related_doctor_id).first()
            if related_doctor is None:
                raise HTTPException(status_code=404, detail="Doctor with ID " + str(related_doctor_id) + " not found")
            association = doctors.insert().values(doctors=related_doctor.id, managedByStaff_1=db_staff.id)
            database.execute(association)
    if staff_data.patients is not None:
        existing_related_patient_ids = [assoc._mapping["patients"] for assoc in database.execute(
            patients.select().where(patients.c["managedByStaff"] == db_staff.id))]

        related_patients_to_remove = set(existing_related_patient_ids) - set(staff_data.patients)
        for related_patient_id in related_patients_to_remove:
            association = patients.delete().where(
                (patients.c["managedByStaff"] == db_staff.id) & (patients.c["patients"] == related_patient_id))
            database.execute(association)

        new_related_patient_ids = set(staff_data.patients) - set(existing_related_patient_ids)
        for related_patient_id in new_related_patient_ids:
            related_patient = database.query(Patient).filter(Patient.id == related_patient_id).first()
            if related_patient is None:
                raise HTTPException(status_code=404, detail="Patient with ID " + str(related_patient_id) + " not found")
            association = patients.insert().values(patients=related_patient.id, managedByStaff=db_staff.id)
            database.execute(association)
    database.commit()
    database.refresh(db_staff)

    related_appointment_ids = database.query(appointments_2.c["appointments_2"]).filter(appointments_2.c["managedByStaff"] == db_staff.id).all()
    related_doctor_ids = database.query(doctors.c["doctors"]).filter(doctors.c["managedByStaff_1"] == db_staff.id).all()
    related_patient_ids = database.query(patients.c["patients"]).filter(patients.c["managedByStaff"] == db_staff.id).all()
    response_data = {
        "staff": db_staff,
        "appointment_ids": [x[0] for x in related_appointment_ids],
        "doctor_ids": [x[0] for x in related_doctor_ids],
        "patient_ids": [x[0] for x in related_patient_ids],
    }
    return response_data


def staff_delete_conflict(db_staff, deleting=None, wholes=()):
    """Why this Staff cannot be deleted (None when it can): a related record
    would be left without a link it requires. Covers the parts deleted with it;
    ``deleting`` holds every record of the delete, since none of them can block it,
    and ``wholes`` the records on the way down to this part."""
    if deleting is None:
        state = sa_inspect(db_staff)
        deleting = [db_staff] + [item[0] for item in state.mapper.cascade_iterator("delete", state)]
    return None


@router.delete("/staff/{staff_id}/", response_model=None, tags=["Staff"])
async def delete_staff(staff_id: int, database: Session = Depends(get_db)):
    db_staff = database.query(Staff).filter(Staff.id == staff_id).first()
    if db_staff is None:
        raise HTTPException(status_code=404, detail="Staff not found")
    conflict = staff_delete_conflict(db_staff)
    if conflict:
        raise HTTPException(status_code=409, detail="Cannot delete Staff " + str(staff_id) + ": " + conflict)
    # Snapshot the columns before deleting: cascading the association-class
    # links loads relationship collections whose back-references would make
    # the JSON encoder recurse endlessly on the live object.
    deleted_staff = {
        attr.key: getattr(db_staff, attr.key)
        for attr in db_staff.__mapper__.column_attrs
    }
    database.delete(db_staff)
    database.commit()
    return deleted_staff

@router.post("/staff/{staff_id}/appointments_2/{appointment_id}/", response_model=None, tags=["Staff Relationships"])
async def add_appointments_2_to_staff(staff_id: int, appointment_id: int, database: Session = Depends(get_db)):
    """Add a Appointment to this Staff's appointments_2 relationship"""
    db_staff = database.query(Staff).filter(Staff.id == staff_id).first()
    if db_staff is None:
        raise HTTPException(status_code=404, detail="Staff not found")

    related_appointment = database.query(Appointment).filter(Appointment.id == appointment_id).first()
    if related_appointment is None:
        raise HTTPException(status_code=404, detail="Appointment not found")

    # Check if relationship already exists
    existing = database.query(appointments_2).filter(
        (appointments_2.c["managedByStaff"] == staff_id) &
        (appointments_2.c["appointments_2"] == appointment_id)
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Relationship already exists")

    # Create the association
    association = appointments_2.insert().values(managedByStaff=staff_id, appointments_2=appointment_id)
    database.execute(association)
    database.commit()

    return {"message": "Appointment added to appointments_2 successfully"}


@router.delete("/staff/{staff_id}/appointments_2/{appointment_id}/", response_model=None, tags=["Staff Relationships"])
async def remove_appointments_2_from_staff(staff_id: int, appointment_id: int, database: Session = Depends(get_db)):
    """Remove a Appointment from this Staff's appointments_2 relationship"""
    db_staff = database.query(Staff).filter(Staff.id == staff_id).first()
    if db_staff is None:
        raise HTTPException(status_code=404, detail="Staff not found")

    # Check if relationship exists
    existing = database.query(appointments_2).filter(
        (appointments_2.c["managedByStaff"] == staff_id) &
        (appointments_2.c["appointments_2"] == appointment_id)
    ).first()

    if not existing:
        raise HTTPException(status_code=404, detail="Relationship not found")


    # Delete the association
    association = appointments_2.delete().where(
        (appointments_2.c["managedByStaff"] == staff_id) &
        (appointments_2.c["appointments_2"] == appointment_id)
    )
    database.execute(association)
    database.commit()

    return {"message": "Appointment removed from appointments_2 successfully"}


@router.get("/staff/{staff_id}/appointments_2/", response_model=None, tags=["Staff Relationships"])
async def get_appointments_2_of_staff(staff_id: int, database: Session = Depends(get_db)):
    """Get all Appointment entities related to this Staff through appointments_2"""
    db_staff = database.query(Staff).filter(Staff.id == staff_id).first()
    if db_staff is None:
        raise HTTPException(status_code=404, detail="Staff not found")

    related_appointment_ids = database.query(appointments_2.c["appointments_2"]).filter(appointments_2.c["managedByStaff"] == staff_id).all()
    related_appointment_list = database.query(Appointment).filter(Appointment.id.in_([id[0] for id in related_appointment_ids])).all()

    return {
        "staff_id": staff_id,
        "appointments_2_count": len(related_appointment_list),
        "appointments_2": related_appointment_list
    }

@router.post("/staff/{staff_id}/doctors/{doctor_id}/", response_model=None, tags=["Staff Relationships"])
async def add_doctors_to_staff(staff_id: int, doctor_id: int, database: Session = Depends(get_db)):
    """Add a Doctor to this Staff's doctors relationship"""
    db_staff = database.query(Staff).filter(Staff.id == staff_id).first()
    if db_staff is None:
        raise HTTPException(status_code=404, detail="Staff not found")

    related_doctor = database.query(Doctor).filter(Doctor.id == doctor_id).first()
    if related_doctor is None:
        raise HTTPException(status_code=404, detail="Doctor not found")

    # Check if relationship already exists
    existing = database.query(doctors).filter(
        (doctors.c["managedByStaff_1"] == staff_id) &
        (doctors.c["doctors"] == doctor_id)
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Relationship already exists")

    # Create the association
    association = doctors.insert().values(managedByStaff_1=staff_id, doctors=doctor_id)
    database.execute(association)
    database.commit()

    return {"message": "Doctor added to doctors successfully"}


@router.delete("/staff/{staff_id}/doctors/{doctor_id}/", response_model=None, tags=["Staff Relationships"])
async def remove_doctors_from_staff(staff_id: int, doctor_id: int, database: Session = Depends(get_db)):
    """Remove a Doctor from this Staff's doctors relationship"""
    db_staff = database.query(Staff).filter(Staff.id == staff_id).first()
    if db_staff is None:
        raise HTTPException(status_code=404, detail="Staff not found")

    # Check if relationship exists
    existing = database.query(doctors).filter(
        (doctors.c["managedByStaff_1"] == staff_id) &
        (doctors.c["doctors"] == doctor_id)
    ).first()

    if not existing:
        raise HTTPException(status_code=404, detail="Relationship not found")


    # Delete the association
    association = doctors.delete().where(
        (doctors.c["managedByStaff_1"] == staff_id) &
        (doctors.c["doctors"] == doctor_id)
    )
    database.execute(association)
    database.commit()

    return {"message": "Doctor removed from doctors successfully"}


@router.get("/staff/{staff_id}/doctors/", response_model=None, tags=["Staff Relationships"])
async def get_doctors_of_staff(staff_id: int, database: Session = Depends(get_db)):
    """Get all Doctor entities related to this Staff through doctors"""
    db_staff = database.query(Staff).filter(Staff.id == staff_id).first()
    if db_staff is None:
        raise HTTPException(status_code=404, detail="Staff not found")

    related_doctor_ids = database.query(doctors.c["doctors"]).filter(doctors.c["managedByStaff_1"] == staff_id).all()
    related_doctor_list = database.query(Doctor).filter(Doctor.id.in_([id[0] for id in related_doctor_ids])).all()

    return {
        "staff_id": staff_id,
        "doctors_count": len(related_doctor_list),
        "doctors": related_doctor_list
    }

@router.post("/staff/{staff_id}/patients/{patient_id}/", response_model=None, tags=["Staff Relationships"])
async def add_patients_to_staff(staff_id: int, patient_id: int, database: Session = Depends(get_db)):
    """Add a Patient to this Staff's patients relationship"""
    db_staff = database.query(Staff).filter(Staff.id == staff_id).first()
    if db_staff is None:
        raise HTTPException(status_code=404, detail="Staff not found")

    related_patient = database.query(Patient).filter(Patient.id == patient_id).first()
    if related_patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")

    # Check if relationship already exists
    existing = database.query(patients).filter(
        (patients.c["managedByStaff"] == staff_id) &
        (patients.c["patients"] == patient_id)
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Relationship already exists")

    # Create the association
    association = patients.insert().values(managedByStaff=staff_id, patients=patient_id)
    database.execute(association)
    database.commit()

    return {"message": "Patient added to patients successfully"}


@router.delete("/staff/{staff_id}/patients/{patient_id}/", response_model=None, tags=["Staff Relationships"])
async def remove_patients_from_staff(staff_id: int, patient_id: int, database: Session = Depends(get_db)):
    """Remove a Patient from this Staff's patients relationship"""
    db_staff = database.query(Staff).filter(Staff.id == staff_id).first()
    if db_staff is None:
        raise HTTPException(status_code=404, detail="Staff not found")

    # Check if relationship exists
    existing = database.query(patients).filter(
        (patients.c["managedByStaff"] == staff_id) &
        (patients.c["patients"] == patient_id)
    ).first()

    if not existing:
        raise HTTPException(status_code=404, detail="Relationship not found")


    # Delete the association
    association = patients.delete().where(
        (patients.c["managedByStaff"] == staff_id) &
        (patients.c["patients"] == patient_id)
    )
    database.execute(association)
    database.commit()

    return {"message": "Patient removed from patients successfully"}


@router.get("/staff/{staff_id}/patients/", response_model=None, tags=["Staff Relationships"])
async def get_patients_of_staff(staff_id: int, database: Session = Depends(get_db)):
    """Get all Patient entities related to this Staff through patients"""
    db_staff = database.query(Staff).filter(Staff.id == staff_id).first()
    if db_staff is None:
        raise HTTPException(status_code=404, detail="Staff not found")

    related_patient_ids = database.query(patients.c["patients"]).filter(patients.c["managedByStaff"] == staff_id).all()
    related_patient_list = database.query(Patient).filter(Patient.id.in_([id[0] for id in related_patient_ids])).all()

    return {
        "staff_id": staff_id,
        "patients_count": len(related_patient_list),
        "patients": related_patient_list
    }



