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
    phone: str

    @field_validator('email', 'name', 'phone')
    @classmethod
    def validate_Person_text_not_blank(cls, v):
        """A required text attribute must not be empty or only whitespace."""
        if v is None:  # optional on subclasses (e.g. Doctor's email/phone)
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
    appointments: Optional[List[int]] = None  # 1:N Relationship
    managedByStaff: Optional[List[int]] = None  # N:M Relationship (optional)


class DoctorCreate(PersonCreate):
    # The specification scopes doctor management to name + specialty; the
    # inherited Person email/phone stay optional contact extras.
    email: Optional[str] = None
    phone: Optional[str] = None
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


