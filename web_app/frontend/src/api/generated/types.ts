// The records and request bodies of the backend API, generated from the domain model
// "Class_Diagram" with the backend (its api_contract.json and API.md say the same).
// Regenerating rewrites this file: put your own types elsewhere.
//
// A relation is written and read under different keys: a create/update body WRITES the
// association end with ids (`<Class>Create`), a record READ back carries the foreign-key
// column `<end>_id` of the side that holds it (`<Class>`). A name this file derives that is
// already a class or enumeration of the model gets a number (`TaskCreate2`).

export type AppointmentStatus = "SCHEDULED" | "DONE" | "CANCELLED";
/** Appointment as every read returns it. */
export interface Appointment {
  id: number;
  durationMinutes: number;
  reason: string;
  startTime: string;
  status: AppointmentStatus;
  doctor_id: number;
  patient_id: number;
}

/** The body that creates or updates Appointment (PUT replaces every field). */
export interface AppointmentCreate {
  durationMinutes: number;
  reason: string;
  startTime: string;
  status: AppointmentStatus;
  prescription?: number[] | null;
  managedByStaff?: number[] | null;
  doctor: number;
  patient: number;
}

/** Appointment with its related records (GET /appointment/?detailed=true). */
export interface AppointmentDetailed extends Appointment {
  doctor: Doctor | null;
  patient: Patient | null;
  managedByStaff: Staff[];
  prescription: Prescription[];
}

/** Filters of GET /appointment/search/: text matches a substring, any other value exactly. */
export interface AppointmentSearch {
  durationMinutes?: number;
  reason?: string;
}

/** Doctor as every read returns it. */
export interface Doctor {
  id: number;
  specialty: string;
  email: string;
  name: string;
  phone: string;
}

/** The body that creates or updates Doctor (PUT replaces every field). */
export interface DoctorCreate {
  email: string;
  name: string;
  phone: string;
  specialty: string;
  appointments_1?: number[] | null;
  managedByStaff_1?: number[] | null;
}

/** Doctor with its related records (GET /doctor/?detailed=true). */
export interface DoctorDetailed extends Doctor {
  managedByStaff_1: Staff[];
  appointments_1: Appointment[];
}

/** Filters of GET /doctor/search/: text matches a substring, any other value exactly. */
export interface DoctorSearch {
  email?: string;
  name?: string;
  phone?: string;
  specialty?: string;
}

/** Patient as every read returns it. */
export interface Patient {
  id: number;
  birthDate: string;
  email: string;
  name: string;
  phone: string;
}

/** The body that creates or updates Patient (PUT replaces every field). */
export interface PatientCreate {
  email: string;
  name: string;
  phone: string;
  birthDate: string;
  appointments?: number[] | null;
  managedByStaff?: number[] | null;
}

/** Patient with its related records (GET /patient/?detailed=true). */
export interface PatientDetailed extends Patient {
  managedByStaff: Staff[];
  appointments: Appointment[];
}

/** Filters of GET /patient/search/: text matches a substring, any other value exactly. */
export interface PatientSearch {
  email?: string;
  name?: string;
  phone?: string;
}

/** Person as every read returns it. */
export interface Person {
  id: number;
  email: string;
  name: string;
  phone: string;
  type: string | null;
}

/** The body that creates or updates Person (PUT replaces every field). */
export interface PersonCreate {
  email: string;
  name: string;
  phone: string;
}

/** Filters of GET /person/search/: text matches a substring, any other value exactly. */
export interface PersonSearch {
  email?: string;
  name?: string;
  phone?: string;
}

/** Prescription as every read returns it. */
export interface Prescription {
  id: number;
  dosage: string;
  instructions: string;
  medication: string;
  appointment_id: number;
}

/** The body that creates or updates Prescription (PUT replaces every field). */
export interface PrescriptionCreate {
  dosage: string;
  instructions: string;
  medication: string;
  appointment: number;
}

/** Prescription with its related records (GET /prescription/?detailed=true). */
export interface PrescriptionDetailed extends Prescription {
  appointment: Appointment | null;
}

/** Filters of GET /prescription/search/: text matches a substring, any other value exactly. */
export interface PrescriptionSearch {
  dosage?: string;
  instructions?: string;
  medication?: string;
}

/** Staff as every read returns it. */
export interface Staff {
  id: number;
  role: string;
  email: string;
  name: string;
  phone: string;
}

/** The body that creates or updates Staff (PUT replaces every field). */
export interface StaffCreate {
  email: string;
  name: string;
  phone: string;
  role: string;
  appointments_2?: number[] | null;
  doctors?: number[] | null;
  patients?: number[] | null;
}

/** Staff with its related records (GET /staff/?detailed=true). */
export interface StaffDetailed extends Staff {
  appointments_2: Appointment[];
  doctors: Doctor[];
  patients: Patient[];
}

/** Filters of GET /staff/search/: text matches a substring, any other value exactly. */
export interface StaffSearch {
  email?: string;
  name?: string;
  phone?: string;
  role?: string;
}
