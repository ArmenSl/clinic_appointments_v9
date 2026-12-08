import enum
import os
# Both spellings are bound on purpose. Generated code uses the trailing-
# underscore aliases so a modelled class named List, Optional or DateTime
# cannot shadow them. The PLAIN names are imported too because this file is
# routinely edited afterwards by an LLM, which writes ordinary Python and has
# no reason to know about the aliasing convention; without the plain names
# such edits fail to import:
#
#     Mapped_[Optional[int]]        undefined name 'Optional'
#     mapped_column(DateTime())     undefined name 'DateTime'
#
# so every aliased name below is bound both ways.
from typing import List, Optional, List as List_, Optional as Optional_
from sqlalchemy import (
    create_engine, Enum, UniqueConstraint as _UniqueConstraint, event as _sa_event,
    Boolean, Column, Date, DateTime, Float, ForeignKey, Integer, Interval,
    PickleType, String, Table, Text, Time,
    Column as Column_, ForeignKey as ForeignKey_, Table as Table_,
    Text as Text_, Boolean as Boolean_, String as String_, Date as Date_,
    Time as Time_, DateTime as DateTime_, Float as Float_, Integer as Integer_,
    Interval as Interval_, PickleType as PickleType_,
)
from sqlalchemy.ext.declarative import AbstractConcreteBase
from sqlalchemy.orm import (
    column_property, DeclarativeBase, Mapped, Mapped as Mapped_, mapped_column,
    relationship
)
from datetime import datetime as dt_datetime, time as dt_time, date as dt_date, timedelta as dt_timedelta
from uuid import uuid4 as _uuid4


def _new_str_id() -> str:
    """Server-side surrogate for string primary keys named ``id``.

    A string PK has no autoincrement; without a default every INSERT dies
    on NOT NULL (the id is in nobody's hands: create schemas rightly
    exclude the server-owned ``id``, so the server must mint it).
    """
    return _uuid4().hex


def _configure_sqlite_engine(engine):
    """Enforce declared foreign keys on every SQLite connection."""
    if engine.dialect.name == "sqlite":
        @_sa_event.listens_for(engine, "connect")
        def _enable_foreign_keys(connection, _record):
            previous_autocommit = getattr(connection, "autocommit", None)
            if previous_autocommit is not None:
                connection.autocommit = True
            cursor = connection.cursor()
            try:
                cursor.execute("PRAGMA foreign_keys=ON")
            finally:
                cursor.close()
                if previous_autocommit is not None:
                    connection.autocommit = previous_autocommit


class Base(DeclarativeBase):
    pass

# Definitions of Enumerations
class AppointmentStatus(enum.Enum):
    SCHEDULED = "SCHEDULED"
    DONE = "DONE"
    CANCELLED = "CANCELLED"


# Tables definition for many-to-many relationships
appointments_2 = Table_(
    "appointments_2",
    Base.metadata,
    Column_("appointments_2", ForeignKey_("appointment.id"), primary_key=True),
    Column_("managedByStaff", ForeignKey_("staff.id"), primary_key=True),
)
doctors = Table_(
    "doctors",
    Base.metadata,
    Column_("doctors", ForeignKey_("doctor.id"), primary_key=True),
    Column_("managedByStaff_1", ForeignKey_("staff.id"), primary_key=True),
)
patients = Table_(
    "patients",
    Base.metadata,
    Column_("managedByStaff", ForeignKey_("staff.id"), primary_key=True),
    Column_("patients", ForeignKey_("patient.id"), primary_key=True),
)

# Tables definition
class Prescription(Base):
    __tablename__ = "prescription"
    id: Mapped_[int] = mapped_column(primary_key=True)
    medication: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    dosage: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    instructions: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    appointment_id: Mapped_[int] = mapped_column(ForeignKey_("appointment.id"))

class Person(AbstractConcreteBase, Base):
    strict_attrs = True
    id: Mapped_[int] = mapped_column(primary_key=True)
    name: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    phone: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    email: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))

class Staff(Person):
    __tablename__ = "staff"
    id: Mapped_[int] = mapped_column(primary_key=True)
    role: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    __mapper_args__ = {
        "polymorphic_identity": "staff",
        "concrete": True,
    }

class Patient(Person):
    __tablename__ = "patient"
    id: Mapped_[int] = mapped_column(primary_key=True)
    birthDate: Mapped_[dt_date] = mapped_column(Date_)
    __mapper_args__ = {
        "polymorphic_identity": "patient",
        "concrete": True,
    }

class Doctor(Person):
    __tablename__ = "doctor"
    id: Mapped_[int] = mapped_column(primary_key=True)
    specialty: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    __mapper_args__ = {
        "polymorphic_identity": "doctor",
        "concrete": True,
    }

class Appointment(Base):
    __tablename__ = "appointment"
    id: Mapped_[int] = mapped_column(primary_key=True)
    startTime: Mapped_[dt_datetime] = mapped_column(DateTime_)
    durationMinutes: Mapped_[int] = mapped_column(Integer_)
    reason: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    status: Mapped_[AppointmentStatus] = mapped_column(Enum(AppointmentStatus))
    doctor_id: Mapped_[int] = mapped_column(ForeignKey_("doctor.id"))
    patient_id: Mapped_[int] = mapped_column(ForeignKey_("patient.id"))


#--- Relationships of the prescription table

Prescription.appointment: Mapped_["Appointment"] = relationship("Appointment", back_populates="prescription", uselist=False, foreign_keys=[Prescription.appointment_id])

#--- Relationships of the staff table
Staff.appointments_2: Mapped_[List_["Appointment"]] = relationship("Appointment", secondary=appointments_2, back_populates="managedByStaff")
Staff.doctors: Mapped_[List_["Doctor"]] = relationship("Doctor", secondary=doctors, back_populates="managedByStaff_1")
Staff.patients: Mapped_[List_["Patient"]] = relationship("Patient", secondary=patients, back_populates="managedByStaff")

#--- Relationships of the patient table
Patient.appointments: Mapped_[List_["Appointment"]] = relationship("Appointment", back_populates="patient", foreign_keys=[Appointment.patient_id])
Patient.managedByStaff: Mapped_[List_["Staff"]] = relationship("Staff", secondary=patients, back_populates="patients")

#--- Relationships of the doctor table
Doctor.appointments_1: Mapped_[List_["Appointment"]] = relationship("Appointment", back_populates="doctor", foreign_keys=[Appointment.doctor_id])
Doctor.managedByStaff_1: Mapped_[List_["Staff"]] = relationship("Staff", secondary=doctors, back_populates="doctors")

#--- Relationships of the appointment table

Appointment.doctor: Mapped_["Doctor"] = relationship("Doctor", back_populates="appointments_1", uselist=False, foreign_keys=[Appointment.doctor_id])
Appointment.managedByStaff: Mapped_[List_["Staff"]] = relationship("Staff", secondary=appointments_2, back_populates="appointments_2")

Appointment.patient: Mapped_["Patient"] = relationship("Patient", back_populates="appointments", uselist=False, foreign_keys=[Appointment.patient_id])
Appointment.prescription: Mapped_[List_["Prescription"]] = relationship("Prescription", back_populates="appointment", foreign_keys=[Prescription.appointment_id])

# Database connection (override the default with the DATABASE_URL environment variable)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/Class_Diagram.db")  # SQLite connection
engine = create_engine(DATABASE_URL)
_configure_sqlite_engine(engine)

if __name__ == "__main__":
    # Create tables in the database only when this module is executed directly,
    # so importing it never touches the database as a side effect.
    if DATABASE_URL.startswith("sqlite"):
        os.makedirs("data", exist_ok=True)  # folder for the default SQLite database
    Base.metadata.create_all(engine, checkfirst=True)