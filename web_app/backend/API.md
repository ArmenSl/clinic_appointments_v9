# Class_Diagram API

Generated from the domain model, like `api_contract.json` (the same facts, machine-readable) and the
frontend's typed client `src/api/generated/client.ts`. Regenerating the backend rewrites this file.

- Base URL: `VITE_API_URL` (default `http://localhost:8000`). Paths end with `/` except `/health` and `/statistics`.
- A relation is WRITTEN by its end name holding ids (`project: 3`, `tags: [1, 2]`) and READ back as a
  foreign-key column (`project_id`) on the record that holds it; lists of related records come from the
  relation routes or `?detailed=true`.
- Errors: a route's own error is `{"error": str, "message": str | object, "detail": str | object}` (show `detail`);
  request validation (422) is `{"detail": [{"loc": [..., field], "msg": str, "type": str}]}`;
  an unexpected failure is a plain-text 500 `Internal Server Error`.

## Enumerations

- `AppointmentStatus`: "SCHEDULED" | "DONE" | "CANCELLED"

## Appointment

- Primary key `id` (int); path parameter `appointment_id` (int).
- Record (what reads return): `id` int, `durationMinutes` int, `reason` str, `startTime` datetime, `status` "SCHEDULED" | "DONE" | "CANCELLED", `doctor_id` int, `patient_id` int
- `AppointmentCreate` (POST and PUT body; PUT replaces every field): `durationMinutes` (int, required), `reason` (str, required), `startTime` (datetime, required), `status` ("SCHEDULED" | "DONE" | "CANCELLED", required), `prescription` (int[], optional, nullable), `managedByStaff` (int[], optional, nullable), `doctor` (int, required), `patient` (int, required)
- `?detailed=true` adds: `doctor` Doctor | null, `patient` Patient | null, `managedByStaff` Staff[], `prescription` Prescription[]

- `GET /appointment/`; query `detailed` bool = false -> `Appointment[]` (a JSON array); with `?detailed=true` each record also carries its relations (see the class)
- `GET /appointment/count/` -> `{"count": int}`
- `GET /appointment/paginated/`; query `skip` int = 0, `limit` int = 100, `detailed` bool = false -> `{"total": int, "skip": int, "limit": int, "data": Appointment[]}`; with `detailed=true` and relations each item of `data` is shaped like GET by id
- `GET /appointment/search/`; query `durationMinutes` int, `reason` str (substring match) -> `Appointment[]` (a JSON array)
- `GET /appointment/{appointment_id}/` -> `{"appointment": Appointment, "staff_ids": int[], "prescription_ids": int[]}` (the record is under `"appointment"`)
- `POST /appointment/`; body `AppointmentCreate` -> `{"appointment": Appointment, "staff_ids": int[], "prescription_ids": int[]}` (the record is under `"appointment"`)
- `POST /appointment/bulk/`; body `AppointmentCreate[]` (a JSON array) -> `{"created_count": int, "created_ids": int[], "message": str}`
- `DELETE /appointment/bulk/`; body `int[]` (a JSON array of ids) -> `{"deleted_count": int, "not_found": int[], "message": str}`
- `PUT /appointment/{appointment_id}/`; body `AppointmentCreate` -> `{"appointment": Appointment, "staff_ids": int[], "prescription_ids": int[]}` (the record is under `"appointment"`)
- `DELETE /appointment/{appointment_id}/` -> `Appointment` record
- `POST /appointment/{appointment_id}/managedByStaff/{staff_id}/` -> `{"message": str}`
- `DELETE /appointment/{appointment_id}/managedByStaff/{staff_id}/` -> `{"message": str}`
- `GET /appointment/{appointment_id}/managedByStaff/` -> `{"appointment_id": id, "managedByStaff_count": int, "managedByStaff": Staff[]}`
- `GET /appointment/{appointment_id}/prescription/` -> `{"appointment_id": id, "prescription_count": int, "prescription": Prescription[]}`

## Doctor

- Primary key `id` (int); path parameter `doctor_id` (int).
- Record (what reads return): `id` int, `specialty` str, `email` str, `name` str, `phone` str
- `DoctorCreate` (POST and PUT body; PUT replaces every field): `email` (str, required), `name` (str, required), `phone` (str, required), `specialty` (str, required), `appointments_1` (int[], optional, nullable), `managedByStaff_1` (int[], optional, nullable)
- `?detailed=true` adds: `managedByStaff_1` Staff[], `appointments_1` Appointment[]

- `GET /doctor/`; query `detailed` bool = false -> `Doctor[]` (a JSON array); with `?detailed=true` each record also carries its relations (see the class)
- `GET /doctor/count/` -> `{"count": int}`
- `GET /doctor/paginated/`; query `skip` int = 0, `limit` int = 100, `detailed` bool = false -> `{"total": int, "skip": int, "limit": int, "data": Doctor[]}`; with `detailed=true` and relations each item of `data` is shaped like GET by id
- `GET /doctor/search/`; query `email` str (substring match), `name` str (substring match), `phone` str (substring match), `specialty` str (substring match) -> `Doctor[]` (a JSON array)
- `GET /doctor/{doctor_id}/` -> `{"doctor": Doctor, "staff_ids": int[], "appointments_1_ids": int[]}` (the record is under `"doctor"`)
- `POST /doctor/`; body `DoctorCreate` -> `{"doctor": Doctor, "staff_ids": int[], "appointments_1_ids": int[]}` (the record is under `"doctor"`)
- `POST /doctor/bulk/`; body `DoctorCreate[]` (a JSON array) -> `{"created_count": int, "created_ids": int[], "message": str}`
- `DELETE /doctor/bulk/`; body `int[]` (a JSON array of ids) -> `{"deleted_count": int, "not_found": int[], "message": str}`
- `PUT /doctor/{doctor_id}/`; body `DoctorCreate` -> `{"doctor": Doctor, "staff_ids": int[], "appointments_1_ids": int[]}` (the record is under `"doctor"`)
- `DELETE /doctor/{doctor_id}/` -> `Doctor` record
- `POST /doctor/{doctor_id}/managedByStaff_1/{staff_id}/` -> `{"message": str}`
- `DELETE /doctor/{doctor_id}/managedByStaff_1/{staff_id}/` -> `{"message": str}`
- `GET /doctor/{doctor_id}/managedByStaff_1/` -> `{"doctor_id": id, "managedByStaff_1_count": int, "managedByStaff_1": Staff[]}`
- `GET /doctor/{doctor_id}/appointments_1/` -> `{"doctor_id": id, "appointments_1_count": int, "appointments_1": Appointment[]}`

## Patient

- Primary key `id` (int); path parameter `patient_id` (int).
- Record (what reads return): `id` int, `birthDate` date, `email` str, `name` str, `phone` str
- `PatientCreate` (POST and PUT body; PUT replaces every field): `email` (str, required), `name` (str, required), `phone` (str, required), `birthDate` (date, required), `appointments` (int[], optional, nullable), `managedByStaff` (int[], optional, nullable)
- `?detailed=true` adds: `managedByStaff` Staff[], `appointments` Appointment[]

- `GET /patient/`; query `detailed` bool = false -> `Patient[]` (a JSON array); with `?detailed=true` each record also carries its relations (see the class)
- `GET /patient/count/` -> `{"count": int}`
- `GET /patient/paginated/`; query `skip` int = 0, `limit` int = 100, `detailed` bool = false -> `{"total": int, "skip": int, "limit": int, "data": Patient[]}`; with `detailed=true` and relations each item of `data` is shaped like GET by id
- `GET /patient/search/`; query `email` str (substring match), `name` str (substring match), `phone` str (substring match) -> `Patient[]` (a JSON array)
- `GET /patient/{patient_id}/` -> `{"patient": Patient, "staff_ids": int[], "appointments_ids": int[]}` (the record is under `"patient"`)
- `POST /patient/`; body `PatientCreate` -> `{"patient": Patient, "staff_ids": int[], "appointments_ids": int[]}` (the record is under `"patient"`)
- `POST /patient/bulk/`; body `PatientCreate[]` (a JSON array) -> `{"created_count": int, "created_ids": int[], "message": str}`
- `DELETE /patient/bulk/`; body `int[]` (a JSON array of ids) -> `{"deleted_count": int, "not_found": int[], "message": str}`
- `PUT /patient/{patient_id}/`; body `PatientCreate` -> `{"patient": Patient, "staff_ids": int[], "appointments_ids": int[]}` (the record is under `"patient"`)
- `DELETE /patient/{patient_id}/` -> `Patient` record
- `POST /patient/{patient_id}/managedByStaff/{staff_id}/` -> `{"message": str}`
- `DELETE /patient/{patient_id}/managedByStaff/{staff_id}/` -> `{"message": str}`
- `GET /patient/{patient_id}/managedByStaff/` -> `{"patient_id": id, "managedByStaff_count": int, "managedByStaff": Staff[]}`
- `GET /patient/{patient_id}/appointments/` -> `{"patient_id": id, "appointments_count": int, "appointments": Appointment[]}`

## Person

- Primary key `id` (int); path parameter `person_id` (int). Abstract: no create.
- Record (what reads return): `id` int, `email` str, `name` str, `phone` str, `type` str | null
- `PersonCreate` (POST and PUT body; PUT replaces every field): `email` (str, required), `name` (str, required), `phone` (str, required)

- `GET /person/` -> `Person[]` (a JSON array)
- `GET /person/count/` -> `{"count": int}`
- `GET /person/paginated/`; query `skip` int = 0, `limit` int = 100, `detailed` bool = false -> `{"total": int, "skip": int, "limit": int, "data": Person[]}`; with `detailed=true` and relations each item of `data` is shaped like GET by id
- `GET /person/search/`; query `email` str (substring match), `name` str (substring match), `phone` str (substring match) -> `Person[]` (a JSON array)
- `GET /person/{person_id}/` -> `{"person": Person}` (the record is under `"person"`)
- `DELETE /person/bulk/`; body `int[]` (a JSON array of ids) -> `{"deleted_count": int, "not_found": int[], "message": str}`
- `PUT /person/{person_id}/`; body `PersonCreate` -> `Person` record
- `DELETE /person/{person_id}/` -> `Person` record

## Prescription

- Primary key `id` (int); path parameter `prescription_id` (int).
- Record (what reads return): `id` int, `dosage` str, `instructions` str, `medication` str, `appointment_id` int
- `PrescriptionCreate` (POST and PUT body; PUT replaces every field): `dosage` (str, required), `instructions` (str, required), `medication` (str, required), `appointment` (int, required)
- `?detailed=true` adds: `appointment` Appointment | null

- `GET /prescription/`; query `detailed` bool = false -> `Prescription[]` (a JSON array); with `?detailed=true` each record also carries its relations (see the class)
- `GET /prescription/count/` -> `{"count": int}`
- `GET /prescription/paginated/`; query `skip` int = 0, `limit` int = 100, `detailed` bool = false -> `{"total": int, "skip": int, "limit": int, "data": Prescription[]}`; with `detailed=true` and relations each item of `data` is shaped like GET by id
- `GET /prescription/search/`; query `dosage` str (substring match), `instructions` str (substring match), `medication` str (substring match) -> `Prescription[]` (a JSON array)
- `GET /prescription/{prescription_id}/` -> `{"prescription": Prescription}` (the record is under `"prescription"`)
- `POST /prescription/`; body `PrescriptionCreate` -> `Prescription` record
- `POST /prescription/bulk/`; body `PrescriptionCreate[]` (a JSON array) -> `{"created_count": int, "created_ids": int[], "message": str}`
- `DELETE /prescription/bulk/`; body `int[]` (a JSON array of ids) -> `{"deleted_count": int, "not_found": int[], "message": str}`
- `PUT /prescription/{prescription_id}/`; body `PrescriptionCreate` -> `Prescription` record
- `DELETE /prescription/{prescription_id}/` -> `Prescription` record

## Staff

- Primary key `id` (int); path parameter `staff_id` (int).
- Record (what reads return): `id` int, `role` str, `email` str, `name` str, `phone` str
- `StaffCreate` (POST and PUT body; PUT replaces every field): `email` (str, required), `name` (str, required), `phone` (str, required), `role` (str, required), `appointments_2` (int[], optional, nullable), `doctors` (int[], optional, nullable), `patients` (int[], optional, nullable)
- `?detailed=true` adds: `appointments_2` Appointment[], `doctors` Doctor[], `patients` Patient[]

- `GET /staff/`; query `detailed` bool = false -> `Staff[]` (a JSON array); with `?detailed=true` each record also carries its relations (see the class)
- `GET /staff/count/` -> `{"count": int}`
- `GET /staff/paginated/`; query `skip` int = 0, `limit` int = 100, `detailed` bool = false -> `{"total": int, "skip": int, "limit": int, "data": Staff[]}`; with `detailed=true` and relations each item of `data` is shaped like GET by id
- `GET /staff/search/`; query `email` str (substring match), `name` str (substring match), `phone` str (substring match), `role` str (substring match) -> `Staff[]` (a JSON array)
- `GET /staff/{staff_id}/` -> `{"staff": Staff, "appointment_ids": int[], "doctor_ids": int[], "patient_ids": int[]}` (the record is under `"staff"`)
- `POST /staff/`; body `StaffCreate` -> `{"staff": Staff, "appointment_ids": int[], "doctor_ids": int[], "patient_ids": int[]}` (the record is under `"staff"`)
- `POST /staff/bulk/`; body `StaffCreate[]` (a JSON array) -> `{"created_count": int, "created_ids": int[], "message": str}`
- `DELETE /staff/bulk/`; body `int[]` (a JSON array of ids) -> `{"deleted_count": int, "not_found": int[], "message": str}`
- `PUT /staff/{staff_id}/`; body `StaffCreate` -> `{"staff": Staff, "appointment_ids": int[], "doctor_ids": int[], "patient_ids": int[]}` (the record is under `"staff"`)
- `DELETE /staff/{staff_id}/` -> `Staff` record
- `POST /staff/{staff_id}/appointments_2/{appointment_id}/` -> `{"message": str}`
- `DELETE /staff/{staff_id}/appointments_2/{appointment_id}/` -> `{"message": str}`
- `GET /staff/{staff_id}/appointments_2/` -> `{"staff_id": id, "appointments_2_count": int, "appointments_2": Appointment[]}`
- `POST /staff/{staff_id}/doctors/{doctor_id}/` -> `{"message": str}`
- `DELETE /staff/{staff_id}/doctors/{doctor_id}/` -> `{"message": str}`
- `GET /staff/{staff_id}/doctors/` -> `{"staff_id": id, "doctors_count": int, "doctors": Doctor[]}`
- `POST /staff/{staff_id}/patients/{patient_id}/` -> `{"message": str}`
- `DELETE /staff/{staff_id}/patients/{patient_id}/` -> `{"message": str}`
- `GET /staff/{staff_id}/patients/` -> `{"staff_id": id, "patients_count": int, "patients": Patient[]}`

## System

- `GET /` -> `{"name": str, "version": str, "status": str}`
- `GET /health` -> `{"status": str, "timestamp": str, "database": str}`
- `GET /statistics` -> `{"<class>_count": int, ..., "total_entities": int}`
