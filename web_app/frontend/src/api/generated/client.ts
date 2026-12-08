// The typed client of the backend API, generated from the domain model "Class_Diagram".
// The backend generated with every HTTP method (as the web app generator does) serves exactly these
// routes; its api_contract.json and API.md describe them. Regenerating rewrites this file: put your
// own calls elsewhere.
//
// Every function returns the plain value: a record, an array of records, a count. The
// backend's wrappers (`{"task": ..., "tag_ids": [...]}`, `{"tags_count": ..., "tags": [...]}`,
// `{"params": {...}}`) never reach the caller. Every failure is thrown as one ApiError.
// Requests go through axios, so the app's axios defaults and interceptors apply to them.
//
// The names this file fixes start with "api"/"Api"/"API" and never end in "Api"; the objects
// generated per class end in "Api" (`taskApi`), so no class name can collide with them.
import axios from "axios";
import type * as T from "./types";

/** The backend's address (VITE_API_URL, without a trailing slash): the one place it is defined. */
export const API_BASE_URL: string = String(import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/+$/, "");

/** GET /<class>/paginated/. */
export interface ApiPage<Item> {
  total: number;
  skip: number;
  limit: number;
  data: Item[];
}

/** POST /<class>/bulk/. */
export interface ApiBulkCreateResult<Id> {
  created_count: number;
  created_ids: Id[];
  message: string;
}

/** DELETE /<class>/bulk/. */
export interface ApiBulkDeleteResult<Id> {
  deleted_count: number;
  not_found: Id[];
  message: string;
}

/** What a method route returns: its result and anything it printed. */
export interface ApiMethodResult<Result> {
  result: Result;
  output: string | null;
}

/**
 * A failed request. `status` is the HTTP status (0 when the backend was not reached),
 * `message` what to show the user, `fields` the message per invalid body field (422),
 * `body` the response body as the backend sent it.
 */
export class ApiError extends Error {
  status: number;
  fields: Record<string, string>;
  body: unknown;

  constructor(status: number, message: string, fields: Record<string, string> = {}, body: unknown = null) {
    super(message);
    Object.setPrototypeOf(this, ApiError.prototype);
    this.name = "ApiError";
    this.status = status;
    this.fields = fields;
    this.body = body;
  }
}

const apiDescribe = (value: unknown): string => (typeof value === "string" ? value : JSON.stringify(value));

/** Every error body the backend sends: {error, message, detail}, FastAPI's 422 {detail: [...]}, plain text. */
const apiErrorFromResponse = (status: number, body: unknown): ApiError => {
  const data = (body && typeof body === "object" ? body : {}) as Record<string, any>;
  const detail = data.detail;
  if (Array.isArray(detail)) {
    const fields: Record<string, string> = {};
    const parts = detail.map((item: any) => {
      const field = Array.isArray(item?.loc) && item.loc.length ? String(item.loc[item.loc.length - 1]) : "field";
      fields[field] = String(item?.msg ?? "invalid");
      return `${field}: ${fields[field]}`;
    });
    return new ApiError(status, parts.join("; "), fields, body);
  }
  if (detail !== undefined && detail !== null && detail !== "") {
    const message = typeof detail === "object" && typeof detail.message === "string" ? detail.message : apiDescribe(detail);
    return new ApiError(status, message, {}, body);
  }
  if (typeof data.message === "string" && data.message) return new ApiError(status, data.message, {}, body);
  if (typeof body === "string" && body) return new ApiError(status, body, {}, body);
  return new ApiError(status, `Request failed with status ${status}`, {}, body);
};

/** A path joined to API_BASE_URL (an http(s) URL is kept as it is), with its query parameters. */
export const apiUrl = (path: string, query?: object): string => {
  const joined = /^https?:\/\//i.test(path) ? path : API_BASE_URL + (path.startsWith("/") ? path : `/${path}`);
  const params = Object.entries(query || {})
    .filter(([, value]) => value !== undefined && value !== null && value !== "")
    .map(([key, value]) => `${encodeURIComponent(key)}=${encodeURIComponent(String(value))}`);
  if (!params.length) return joined;
  return joined + (joined.includes("?") ? "&" : "?") + params.join("&");
};

/** One request to the backend: the response body, or an ApiError. */
export async function apiRequest<R>(method: string, path: string, options: { query?: object; body?: unknown } = {}): Promise<R> {
  try {
    const response = await axios.request<R>({ method, url: apiUrl(path, options.query), data: options.body });
    return response.data;
  } catch (err) {
    if (!axios.isAxiosError(err)) throw err;
    if (err.response) throw apiErrorFromResponse(err.response.status, err.response.data);
    throw new ApiError(0, "Network error. Please try again.", {}, err);
  }
}

const apiSegment = (value: string | number): string => encodeURIComponent(String(value));

/** The Appointment routes (/appointment/). */
export const appointmentApi = {
  /** GET /appointment/ */
  list: (): Promise<T.Appointment[]> => apiRequest<T.Appointment[]>("GET", "/appointment/"),
  /** GET /appointment/?detailed=true: each record with its related records. */
  listDetailed: (): Promise<T.AppointmentDetailed[]> =>
    apiRequest<T.AppointmentDetailed[]>("GET", "/appointment/", { query: { detailed: true } }),
  /** GET /appointment/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/appointment/count/")).count,
  /** GET /appointment/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Appointment>> =>
    apiRequest<ApiPage<T.Appointment>>("GET", "/appointment/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /appointment/search/ */
  search: (filters: T.AppointmentSearch): Promise<T.Appointment[]> =>
    apiRequest<T.Appointment[]>("GET", "/appointment/search/", { query: filters }),
  /** GET /appointment/{appointment_id}/ */
  get: async (appointment_id: number): Promise<T.Appointment> =>
    (await apiRequest<{ appointment: T.Appointment }>("GET", `/appointment/${apiSegment(appointment_id)}/`)).appointment,
  /** POST /appointment/ */
  create: async (body: T.AppointmentCreate): Promise<T.Appointment> =>
    (await apiRequest<{ appointment: T.Appointment }>("POST", `/appointment/`, { body })).appointment,
  /** POST /appointment/bulk/ */
  bulkCreate: (items: T.AppointmentCreate[]): Promise<ApiBulkCreateResult<number>> =>
    apiRequest<ApiBulkCreateResult<number>>("POST", "/appointment/bulk/", { body: items }),
  /** PUT /appointment/{appointment_id}/: replaces every field. */
  update: async (appointment_id: number, body: T.AppointmentCreate): Promise<T.Appointment> =>
    (await apiRequest<{ appointment: T.Appointment }>("PUT", `/appointment/${apiSegment(appointment_id)}/`, { body })).appointment,
  /** DELETE /appointment/{appointment_id}/: returns the deleted record. */
  delete: (appointment_id: number): Promise<T.Appointment> =>
    apiRequest<T.Appointment>("DELETE", `/appointment/${apiSegment(appointment_id)}/`),
  /** DELETE /appointment/bulk/ */
  bulkDelete: (ids: number[]): Promise<ApiBulkDeleteResult<number>> =>
    apiRequest<ApiBulkDeleteResult<number>>("DELETE", "/appointment/bulk/", { body: ids }),
  relations: {
    managedByStaff: {
      /** GET /appointment/{appointment_id}/managedByStaff/: the related Staff records. */
      list: async (appointment_id: number): Promise<T.Staff[]> =>
        (await apiRequest<{ managedByStaff: T.Staff[] }>("GET", `/appointment/${apiSegment(appointment_id)}/managedByStaff/`)).managedByStaff,
      /** POST /appointment/{appointment_id}/managedByStaff/{staff_id}/ */
      add: async (appointment_id: number, staff_id: number): Promise<void> => {
        await apiRequest("POST", `/appointment/${apiSegment(appointment_id)}/managedByStaff/${apiSegment(staff_id)}/`);
      },
      /** DELETE /appointment/{appointment_id}/managedByStaff/{staff_id}/ */
      remove: async (appointment_id: number, staff_id: number): Promise<void> => {
        await apiRequest("DELETE", `/appointment/${apiSegment(appointment_id)}/managedByStaff/${apiSegment(staff_id)}/`);
      },
    },
    prescription: {
      /** GET /appointment/{appointment_id}/prescription/: the related Prescription records. */
      list: async (appointment_id: number): Promise<T.Prescription[]> =>
        (await apiRequest<{ prescription: T.Prescription[] }>("GET", `/appointment/${apiSegment(appointment_id)}/prescription/`)).prescription,
    },
  },
};

/** The Doctor routes (/doctor/). */
export const doctorApi = {
  /** GET /doctor/ */
  list: (): Promise<T.Doctor[]> => apiRequest<T.Doctor[]>("GET", "/doctor/"),
  /** GET /doctor/?detailed=true: each record with its related records. */
  listDetailed: (): Promise<T.DoctorDetailed[]> =>
    apiRequest<T.DoctorDetailed[]>("GET", "/doctor/", { query: { detailed: true } }),
  /** GET /doctor/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/doctor/count/")).count,
  /** GET /doctor/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Doctor>> =>
    apiRequest<ApiPage<T.Doctor>>("GET", "/doctor/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /doctor/search/ */
  search: (filters: T.DoctorSearch): Promise<T.Doctor[]> =>
    apiRequest<T.Doctor[]>("GET", "/doctor/search/", { query: filters }),
  /** GET /doctor/{doctor_id}/ */
  get: async (doctor_id: number): Promise<T.Doctor> =>
    (await apiRequest<{ doctor: T.Doctor }>("GET", `/doctor/${apiSegment(doctor_id)}/`)).doctor,
  /** POST /doctor/ */
  create: async (body: T.DoctorCreate): Promise<T.Doctor> =>
    (await apiRequest<{ doctor: T.Doctor }>("POST", `/doctor/`, { body })).doctor,
  /** POST /doctor/bulk/ */
  bulkCreate: (items: T.DoctorCreate[]): Promise<ApiBulkCreateResult<number>> =>
    apiRequest<ApiBulkCreateResult<number>>("POST", "/doctor/bulk/", { body: items }),
  /** PUT /doctor/{doctor_id}/: replaces every field. */
  update: async (doctor_id: number, body: T.DoctorCreate): Promise<T.Doctor> =>
    (await apiRequest<{ doctor: T.Doctor }>("PUT", `/doctor/${apiSegment(doctor_id)}/`, { body })).doctor,
  /** DELETE /doctor/{doctor_id}/: returns the deleted record. */
  delete: (doctor_id: number): Promise<T.Doctor> =>
    apiRequest<T.Doctor>("DELETE", `/doctor/${apiSegment(doctor_id)}/`),
  /** DELETE /doctor/bulk/ */
  bulkDelete: (ids: number[]): Promise<ApiBulkDeleteResult<number>> =>
    apiRequest<ApiBulkDeleteResult<number>>("DELETE", "/doctor/bulk/", { body: ids }),
  relations: {
    managedByStaff_1: {
      /** GET /doctor/{doctor_id}/managedByStaff_1/: the related Staff records. */
      list: async (doctor_id: number): Promise<T.Staff[]> =>
        (await apiRequest<{ managedByStaff_1: T.Staff[] }>("GET", `/doctor/${apiSegment(doctor_id)}/managedByStaff_1/`)).managedByStaff_1,
      /** POST /doctor/{doctor_id}/managedByStaff_1/{staff_id}/ */
      add: async (doctor_id: number, staff_id: number): Promise<void> => {
        await apiRequest("POST", `/doctor/${apiSegment(doctor_id)}/managedByStaff_1/${apiSegment(staff_id)}/`);
      },
      /** DELETE /doctor/{doctor_id}/managedByStaff_1/{staff_id}/ */
      remove: async (doctor_id: number, staff_id: number): Promise<void> => {
        await apiRequest("DELETE", `/doctor/${apiSegment(doctor_id)}/managedByStaff_1/${apiSegment(staff_id)}/`);
      },
    },
    appointments_1: {
      /** GET /doctor/{doctor_id}/appointments_1/: the related Appointment records. */
      list: async (doctor_id: number): Promise<T.Appointment[]> =>
        (await apiRequest<{ appointments_1: T.Appointment[] }>("GET", `/doctor/${apiSegment(doctor_id)}/appointments_1/`)).appointments_1,
    },
  },
};

/** The Patient routes (/patient/). */
export const patientApi = {
  /** GET /patient/ */
  list: (): Promise<T.Patient[]> => apiRequest<T.Patient[]>("GET", "/patient/"),
  /** GET /patient/?detailed=true: each record with its related records. */
  listDetailed: (): Promise<T.PatientDetailed[]> =>
    apiRequest<T.PatientDetailed[]>("GET", "/patient/", { query: { detailed: true } }),
  /** GET /patient/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/patient/count/")).count,
  /** GET /patient/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Patient>> =>
    apiRequest<ApiPage<T.Patient>>("GET", "/patient/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /patient/search/ */
  search: (filters: T.PatientSearch): Promise<T.Patient[]> =>
    apiRequest<T.Patient[]>("GET", "/patient/search/", { query: filters }),
  /** GET /patient/{patient_id}/ */
  get: async (patient_id: number): Promise<T.Patient> =>
    (await apiRequest<{ patient: T.Patient }>("GET", `/patient/${apiSegment(patient_id)}/`)).patient,
  /** POST /patient/ */
  create: async (body: T.PatientCreate): Promise<T.Patient> =>
    (await apiRequest<{ patient: T.Patient }>("POST", `/patient/`, { body })).patient,
  /** POST /patient/bulk/ */
  bulkCreate: (items: T.PatientCreate[]): Promise<ApiBulkCreateResult<number>> =>
    apiRequest<ApiBulkCreateResult<number>>("POST", "/patient/bulk/", { body: items }),
  /** PUT /patient/{patient_id}/: replaces every field. */
  update: async (patient_id: number, body: T.PatientCreate): Promise<T.Patient> =>
    (await apiRequest<{ patient: T.Patient }>("PUT", `/patient/${apiSegment(patient_id)}/`, { body })).patient,
  /** DELETE /patient/{patient_id}/: returns the deleted record. */
  delete: (patient_id: number): Promise<T.Patient> =>
    apiRequest<T.Patient>("DELETE", `/patient/${apiSegment(patient_id)}/`),
  /** DELETE /patient/bulk/ */
  bulkDelete: (ids: number[]): Promise<ApiBulkDeleteResult<number>> =>
    apiRequest<ApiBulkDeleteResult<number>>("DELETE", "/patient/bulk/", { body: ids }),
  relations: {
    managedByStaff: {
      /** GET /patient/{patient_id}/managedByStaff/: the related Staff records. */
      list: async (patient_id: number): Promise<T.Staff[]> =>
        (await apiRequest<{ managedByStaff: T.Staff[] }>("GET", `/patient/${apiSegment(patient_id)}/managedByStaff/`)).managedByStaff,
      /** POST /patient/{patient_id}/managedByStaff/{staff_id}/ */
      add: async (patient_id: number, staff_id: number): Promise<void> => {
        await apiRequest("POST", `/patient/${apiSegment(patient_id)}/managedByStaff/${apiSegment(staff_id)}/`);
      },
      /** DELETE /patient/{patient_id}/managedByStaff/{staff_id}/ */
      remove: async (patient_id: number, staff_id: number): Promise<void> => {
        await apiRequest("DELETE", `/patient/${apiSegment(patient_id)}/managedByStaff/${apiSegment(staff_id)}/`);
      },
    },
    appointments: {
      /** GET /patient/{patient_id}/appointments/: the related Appointment records. */
      list: async (patient_id: number): Promise<T.Appointment[]> =>
        (await apiRequest<{ appointments: T.Appointment[] }>("GET", `/patient/${apiSegment(patient_id)}/appointments/`)).appointments,
    },
  },
};

/** The Person routes (/person/). */
export const personApi = {
  /** GET /person/ */
  list: (): Promise<T.Person[]> => apiRequest<T.Person[]>("GET", "/person/"),
  /** GET /person/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/person/count/")).count,
  /** GET /person/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Person>> =>
    apiRequest<ApiPage<T.Person>>("GET", "/person/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /person/search/ */
  search: (filters: T.PersonSearch): Promise<T.Person[]> =>
    apiRequest<T.Person[]>("GET", "/person/search/", { query: filters }),
  /** GET /person/{person_id}/ */
  get: async (person_id: number): Promise<T.Person> =>
    (await apiRequest<{ person: T.Person }>("GET", `/person/${apiSegment(person_id)}/`)).person,
  /** PUT /person/{person_id}/: replaces every field. */
  update: async (person_id: number, body: T.PersonCreate): Promise<T.Person> =>
    apiRequest<T.Person>("PUT", `/person/${apiSegment(person_id)}/`, { body }),
  /** DELETE /person/{person_id}/: returns the deleted record. */
  delete: (person_id: number): Promise<T.Person> =>
    apiRequest<T.Person>("DELETE", `/person/${apiSegment(person_id)}/`),
  /** DELETE /person/bulk/ */
  bulkDelete: (ids: number[]): Promise<ApiBulkDeleteResult<number>> =>
    apiRequest<ApiBulkDeleteResult<number>>("DELETE", "/person/bulk/", { body: ids }),
};

/** The Prescription routes (/prescription/). */
export const prescriptionApi = {
  /** GET /prescription/ */
  list: (): Promise<T.Prescription[]> => apiRequest<T.Prescription[]>("GET", "/prescription/"),
  /** GET /prescription/?detailed=true: each record with its related records. */
  listDetailed: (): Promise<T.PrescriptionDetailed[]> =>
    apiRequest<T.PrescriptionDetailed[]>("GET", "/prescription/", { query: { detailed: true } }),
  /** GET /prescription/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/prescription/count/")).count,
  /** GET /prescription/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Prescription>> =>
    apiRequest<ApiPage<T.Prescription>>("GET", "/prescription/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /prescription/search/ */
  search: (filters: T.PrescriptionSearch): Promise<T.Prescription[]> =>
    apiRequest<T.Prescription[]>("GET", "/prescription/search/", { query: filters }),
  /** GET /prescription/{prescription_id}/ */
  get: async (prescription_id: number): Promise<T.Prescription> =>
    (await apiRequest<{ prescription: T.Prescription }>("GET", `/prescription/${apiSegment(prescription_id)}/`)).prescription,
  /** POST /prescription/ */
  create: async (body: T.PrescriptionCreate): Promise<T.Prescription> =>
    apiRequest<T.Prescription>("POST", `/prescription/`, { body }),
  /** POST /prescription/bulk/ */
  bulkCreate: (items: T.PrescriptionCreate[]): Promise<ApiBulkCreateResult<number>> =>
    apiRequest<ApiBulkCreateResult<number>>("POST", "/prescription/bulk/", { body: items }),
  /** PUT /prescription/{prescription_id}/: replaces every field. */
  update: async (prescription_id: number, body: T.PrescriptionCreate): Promise<T.Prescription> =>
    apiRequest<T.Prescription>("PUT", `/prescription/${apiSegment(prescription_id)}/`, { body }),
  /** DELETE /prescription/{prescription_id}/: returns the deleted record. */
  delete: (prescription_id: number): Promise<T.Prescription> =>
    apiRequest<T.Prescription>("DELETE", `/prescription/${apiSegment(prescription_id)}/`),
  /** DELETE /prescription/bulk/ */
  bulkDelete: (ids: number[]): Promise<ApiBulkDeleteResult<number>> =>
    apiRequest<ApiBulkDeleteResult<number>>("DELETE", "/prescription/bulk/", { body: ids }),
};

/** The Staff routes (/staff/). */
export const staffApi = {
  /** GET /staff/ */
  list: (): Promise<T.Staff[]> => apiRequest<T.Staff[]>("GET", "/staff/"),
  /** GET /staff/?detailed=true: each record with its related records. */
  listDetailed: (): Promise<T.StaffDetailed[]> =>
    apiRequest<T.StaffDetailed[]>("GET", "/staff/", { query: { detailed: true } }),
  /** GET /staff/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/staff/count/")).count,
  /** GET /staff/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Staff>> =>
    apiRequest<ApiPage<T.Staff>>("GET", "/staff/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /staff/search/ */
  search: (filters: T.StaffSearch): Promise<T.Staff[]> =>
    apiRequest<T.Staff[]>("GET", "/staff/search/", { query: filters }),
  /** GET /staff/{staff_id}/ */
  get: async (staff_id: number): Promise<T.Staff> =>
    (await apiRequest<{ staff: T.Staff }>("GET", `/staff/${apiSegment(staff_id)}/`)).staff,
  /** POST /staff/ */
  create: async (body: T.StaffCreate): Promise<T.Staff> =>
    (await apiRequest<{ staff: T.Staff }>("POST", `/staff/`, { body })).staff,
  /** POST /staff/bulk/ */
  bulkCreate: (items: T.StaffCreate[]): Promise<ApiBulkCreateResult<number>> =>
    apiRequest<ApiBulkCreateResult<number>>("POST", "/staff/bulk/", { body: items }),
  /** PUT /staff/{staff_id}/: replaces every field. */
  update: async (staff_id: number, body: T.StaffCreate): Promise<T.Staff> =>
    (await apiRequest<{ staff: T.Staff }>("PUT", `/staff/${apiSegment(staff_id)}/`, { body })).staff,
  /** DELETE /staff/{staff_id}/: returns the deleted record. */
  delete: (staff_id: number): Promise<T.Staff> =>
    apiRequest<T.Staff>("DELETE", `/staff/${apiSegment(staff_id)}/`),
  /** DELETE /staff/bulk/ */
  bulkDelete: (ids: number[]): Promise<ApiBulkDeleteResult<number>> =>
    apiRequest<ApiBulkDeleteResult<number>>("DELETE", "/staff/bulk/", { body: ids }),
  relations: {
    appointments_2: {
      /** GET /staff/{staff_id}/appointments_2/: the related Appointment records. */
      list: async (staff_id: number): Promise<T.Appointment[]> =>
        (await apiRequest<{ appointments_2: T.Appointment[] }>("GET", `/staff/${apiSegment(staff_id)}/appointments_2/`)).appointments_2,
      /** POST /staff/{staff_id}/appointments_2/{appointment_id}/ */
      add: async (staff_id: number, appointment_id: number): Promise<void> => {
        await apiRequest("POST", `/staff/${apiSegment(staff_id)}/appointments_2/${apiSegment(appointment_id)}/`);
      },
      /** DELETE /staff/{staff_id}/appointments_2/{appointment_id}/ */
      remove: async (staff_id: number, appointment_id: number): Promise<void> => {
        await apiRequest("DELETE", `/staff/${apiSegment(staff_id)}/appointments_2/${apiSegment(appointment_id)}/`);
      },
    },
    doctors: {
      /** GET /staff/{staff_id}/doctors/: the related Doctor records. */
      list: async (staff_id: number): Promise<T.Doctor[]> =>
        (await apiRequest<{ doctors: T.Doctor[] }>("GET", `/staff/${apiSegment(staff_id)}/doctors/`)).doctors,
      /** POST /staff/{staff_id}/doctors/{doctor_id}/ */
      add: async (staff_id: number, doctor_id: number): Promise<void> => {
        await apiRequest("POST", `/staff/${apiSegment(staff_id)}/doctors/${apiSegment(doctor_id)}/`);
      },
      /** DELETE /staff/{staff_id}/doctors/{doctor_id}/ */
      remove: async (staff_id: number, doctor_id: number): Promise<void> => {
        await apiRequest("DELETE", `/staff/${apiSegment(staff_id)}/doctors/${apiSegment(doctor_id)}/`);
      },
    },
    patients: {
      /** GET /staff/{staff_id}/patients/: the related Patient records. */
      list: async (staff_id: number): Promise<T.Patient[]> =>
        (await apiRequest<{ patients: T.Patient[] }>("GET", `/staff/${apiSegment(staff_id)}/patients/`)).patients,
      /** POST /staff/{staff_id}/patients/{patient_id}/ */
      add: async (staff_id: number, patient_id: number): Promise<void> => {
        await apiRequest("POST", `/staff/${apiSegment(staff_id)}/patients/${apiSegment(patient_id)}/`);
      },
      /** DELETE /staff/{staff_id}/patients/{patient_id}/ */
      remove: async (staff_id: number, patient_id: number): Promise<void> => {
        await apiRequest("DELETE", `/staff/${apiSegment(staff_id)}/patients/${apiSegment(patient_id)}/`);
      },
    },
  },
};

/** The routes every generated backend has. */
export const apiSystem = {
  /** GET / */
  root: (): Promise<{ name: string; version: string; status: string }> => apiRequest("GET", "/"),
  /** GET /health */
  health: (): Promise<{ status: string; timestamp: string; database: string }> => apiRequest("GET", "/health"),
  /** GET /statistics: `<class>_count` per class and `total_entities`. */
  statistics: (): Promise<Record<string, number>> => apiRequest("GET", "/statistics"),
};