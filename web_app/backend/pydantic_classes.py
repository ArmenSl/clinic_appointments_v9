from datetime import datetime, date, time
from typing import Any, List, Optional, Union, Set
from enum import Enum
from pydantic import BaseModel, Field, field_validator

from abc import ABC, abstractmethod

############################################
# Enumerations are defined here
############################################

class AppointmentStatus(Enum):
    SCHEDULED = "SCHEDULED"
    DONE = "DONE"
    CANCELLED = "CANCELLED"

############################################
# Classes are defined here
############################################
class PrescriptionCreate(BaseModel):
    dosage: str
    instructions: str
    medication: str
    appointment: int  # N:1 Relationship (mandatory)

    @field_validator('dosage', 'instructions', 'medication')
    @classmethod
    def validate_Prescription_text_not_blank(cls, v):
        """A required text attribute must not be empty or only whitespace."""
        if not v.strip():
            raise ValueError("must not be empty")
        return v


class PersonCreate(ABC, BaseModel):
    email: str
    name: str

    @field_validator('email', 'name')
    @classmethod
    def validate_Person_text_not_blank(cls, v):
        """A required text attribute must not be empty or only whitespace."""
        if v is None:  # optional on subclasses (e.g. Doctor's email)
            return v
        if not v.strip():
            raise ValueError("must not be empty")
        return v


class StaffCreate(PersonCreate):
    role: str
    appointments_2: Optional[List[int]] = None  # N:M Relationship (optional)
    doctors: Optional[List[int]] = None  # N:M Relationship (optional)
    patients: Optional[List[int]] = None  # N:M Relationship (optional)

    @field_validator('role')
    @classmethod
    def validate_Staff_text_not_blank(cls, v):
        """A required text attribute must not be empty or only whitespace."""
        if not v.strip():
            raise ValueError("must not be empty")
        return v


class PatientCreate(PersonCreate):
    birthDate: date
    # The specification manages patients with name, birth date, phone and email.
    # Phone stays an optional contact detail: omitting it must not refuse a
    # patient (the create endpoint used to accept bodies without phone).
    phone: Optional[str] = None
    appointments: Optional[List[int]] = None  # 1:N Relationship
    managedByStaff: Optional[List[int]] = None  # N:M Relationship (optional)

    @field_validator('phone')
    @classmethod
    def validate_Patient_phone_not_blank(cls, v):
        """When provided, a text attribute must not be empty or only whitespace."""
        if v is None:
            return v
        if not v.strip():
            raise ValueError("must not be empty")
        return v


class DoctorCreate(PersonCreate):
    # The specification scopes doctor management to name + specialty; the
    # inherited Person email stays an optional contact extra.
    email: Optional[str] = None
    specialty: str
    appointments_1: Optional[List[int]] = None  # 1:N Relationship
    managedByStaff_1: Optional[List[int]] = None  # N:M Relationship (optional)

    @field_validator('specialty')
    @classmethod
    def validate_Doctor_text_not_blank(cls, v):
        """A required text attribute must not be empty or only whitespace."""
        if not v.strip():
            raise ValueError("must not be empty")
        return v


class AppointmentCreate(BaseModel):
    durationMinutes: int = Field(gt=0)
    reason: str
    startTime: datetime
    status: AppointmentStatus
    managedByStaff: Optional[List[int]] = None  # N:M Relationship (optional)
    doctor: int  # N:1 Relationship (mandatory)
    patient: int  # N:1 Relationship (mandatory)
    prescription: Optional[List[int]] = None  # 1:N Relationship

    @field_validator('reason')
    @classmethod
    def validate_Appointment_text_not_blank(cls, v):
        """A required text attribute must not be empty or only whitespace."""
        if not v.strip():
            raise ValueError("must not be empty")
        return v


