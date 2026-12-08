"""Shared scheduling rule: a doctor cannot have two overlapping appointments.

Cancelled appointments are ignored (spec: "a doctor cannot have two overlapping
appointments (cancelled ones aside)"). Every mutation path that can create an
overlap uses these helpers: appointment create/update/bulk create, and the
doctor create/update ``appointments_1`` reassignment paths.
"""
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.orm import Session

from sql_alchemy import Appointment, AppointmentStatus, Doctor


def _status_name(status) -> str:
    if status is None:
        return ""
    return getattr(status, "name", str(status))


def _naive(value: datetime) -> datetime:
    # SQLite DateTime columns store naive timestamps; compare like with like.
    return value.replace(tzinfo=None) if value.tzinfo else value


def _interval(start: datetime, duration_minutes: int):
    start = _naive(start)
    return start, start + timedelta(minutes=duration_minutes)


def _overlaps(start_a, duration_a, start_b, duration_b) -> bool:
    a0, a1 = _interval(start_a, duration_a)
    b0, b1 = _interval(start_b, duration_b)
    # Touching endpoints (one ends exactly when the other starts) do not overlap.
    return a0 < b1 and b0 < a1


def _conflict_message(doctor, other: Appointment, start: datetime, duration_minutes: int) -> str:
    start_naive, end_naive = _interval(start, duration_minutes)
    doctor_label = f"{doctor.name} (id {doctor.id})" if doctor is not None else "this doctor"
    return (
        f"Doctor {doctor_label} already has appointment {other.id} starting at "
        f"{_naive(other.startTime).isoformat(sep=' ')} ({other.durationMinutes} minutes), "
        f"which overlaps the requested time {start_naive.isoformat(sep=' ')} to "
        f"{end_naive.isoformat(sep=' ')}. A doctor cannot have two overlapping appointments "
        "(cancelled ones aside). Choose another time or doctor, or cancel the conflicting appointment."
    )


def doctor_overlap_conflict(
    database: Session,
    doctor_id,
    start_time,
    duration_minutes,
    status,
    exclude_id=None,
) -> Optional[str]:
    """Clear refusal message when [start_time, start_time + duration_minutes)
    would overlap another non-cancelled appointment of the same doctor; None
    when the slot is free. ``exclude_id`` skips the appointment being edited.
    Rows flushed earlier in the same transaction (e.g. previous bulk items)
    are visible to the query, so intra-batch overlaps are caught too."""
    if doctor_id is None or start_time is None or duration_minutes is None:
        return None
    if _status_name(status) == AppointmentStatus.CANCELLED.name:
        return None
    query = database.query(Appointment).filter(
        Appointment.doctor_id == doctor_id,
        Appointment.status != AppointmentStatus.CANCELLED,
    )
    if exclude_id is not None:
        query = query.filter(Appointment.id != exclude_id)
    for other in query.all():
        if _overlaps(start_time, duration_minutes, other.startTime, other.durationMinutes):
            doctor = database.query(Doctor).filter(Doctor.id == doctor_id).first()
            return _conflict_message(doctor, other, start_time, duration_minutes)
    return None


def doctor_reassign_conflict(database: Session, doctor_id, appointments) -> Optional[str]:
    """Same rule for moving existing appointments to another doctor (the
    ``appointments_1`` attach paths of doctor create/update). Checks each moved
    appointment against the target doctor's existing non-cancelled appointments
    and against the other appointments moved in the same request."""
    active = [a for a in appointments if _status_name(a.status) != AppointmentStatus.CANCELLED.name]
    if not active:
        return None
    moving_ids = {a.id for a in appointments}
    existing = database.query(Appointment).filter(
        Appointment.doctor_id == doctor_id,
        Appointment.status != AppointmentStatus.CANCELLED,
        Appointment.id.notin_(moving_ids),
    ).all()
    doctor = database.query(Doctor).filter(Doctor.id == doctor_id).first()
    for appointment in active:
        for other in existing + active:
            if other.id == appointment.id:
                continue
            if _overlaps(appointment.startTime, appointment.durationMinutes, other.startTime, other.durationMinutes):
                return _conflict_message(doctor, other, appointment.startTime, appointment.durationMinutes)
    return None
