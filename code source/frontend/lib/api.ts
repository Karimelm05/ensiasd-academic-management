// Hardcoded for debugging to ensure we hit the right backend
import { authHeaders, handleUnauthorized } from "./session"
const API_BASE_URL = "http://localhost:5000/api/v1"

// ApiError class for better error handling
export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
    public response?: any
  ) {
    super(message)
    this.name = 'ApiError'
  }
}

export interface AdminDashboardStatistics {
  total_professors: number
  total_students: number
  total_classrooms: number
}

export interface AdminDashboardSession {
  id: number
  name: string
  academic_year: string
  start_date: string
  end_date: string
  is_active: boolean
}

export interface AdminDashboardTimetableStatus {
  generation_id: string
  status: string
  algorithm: string
  success_rate: number
  time_seconds: number
}

export interface AdminDashboardEvent {
  id: number
  name: string
  type: string
  date: string | null
  status: string
}

export interface AdminDashboardConflict {
  id: number
  schedule_id: number
  conflict_type: string
  conflict_reason: string
  module_name: string
  resolution_status: string
}

export interface AdminDashboardSchedule {
  id: number
  date: string | null
  start_time: string | null
  end_time: string | null
  session_type: string
  module_name: string | null
  professor_name: string | null
  room_name: string | null
  status: string
}

export interface AdminDashboardNotification {
  id: number
  user_id: number
  user_name: string | null
  title: string
  message: string
  type: string
  is_read: boolean
  created_at: string | null
}

export interface AdminDashboardResponse {
  statistics: AdminDashboardStatistics
  current_academic_session: AdminDashboardSession | null
  timetable_generation_status: AdminDashboardTimetableStatus | null
  unresolved_conflicts: number
  conflicts: AdminDashboardConflict[]
  upcoming_events: AdminDashboardEvent[]
  recent_schedules: AdminDashboardSchedule[]
  notifications: AdminDashboardNotification[]
}

export interface ProfessorWorkloadItem {
  id: number
  name: string
  email: string | null
  professor_type: string
  max_hours: number
  current_hours: number
  utilization_percentage: number
  is_overloaded: boolean
}

async function apiGet<T>(path: string): Promise<T> {
  const url = `${API_BASE_URL}${path}`
  console.log(`Fetching: ${url}`) // Debug log
  const res = await fetch(url, {
    credentials: "include",
    headers: authHeaders(),
  })

  if (!res.ok) {
    if (res.status === 401 && !path.includes("/login")) handleUnauthorized()
    const data = await res.json().catch(() => ({}))
    throw new ApiError(
      data.error || data.message || `API GET ${url} failed: ${res.status} ${res.statusText}`,
      res.status,
      data
    )
  }

  return res.json() as Promise<T>
}

async function apiPost<T>(path: string, body: any): Promise<T> {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    method: "POST",
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...authHeaders(),
    },
    body: JSON.stringify(body),
  })

  if (!res.ok) {
    if (res.status === 401 && !path.includes("/login")) handleUnauthorized()
    const data = await res.json().catch(() => ({}))
    throw new ApiError(
      data.error || data.message || `API POST ${path} failed: ${res.status} ${res.statusText}`,
      res.status,
      data
    )
  }

  return res.json() as Promise<T>
}

// ========== AUTH / ADMIN LOGIN ==========
export interface AdminLoginRequest {
  email: string
  password: string
}

export interface AdminLoginResponse {
  message: string
  token: string
  admin: {
    id: number
    user_id: number
    name: string
    email: string
    department?: string
    permissions?: string
  }
}

export async function adminLogin(payload: AdminLoginRequest | { email: string; password: string }): Promise<AdminLoginResponse> {
  // Support both formats for compatibility
  const body = 'email' in payload && 'password' in payload
    ? payload
    : { email: (payload as AdminLoginRequest).email, password: (payload as AdminLoginRequest).password }
  return apiPost<AdminLoginResponse>("/admin/login", body)
}

// Generic auth login for all roles
export interface AuthLoginRequest {
  email: string
  password: string
  role: "admin" | "professor" | "student"
}

export interface AuthLoginResponse {
  token: string
  message: string
  role: "admin" | "professor" | "student"
  admin?: AdminLoginResponse["admin"]
  professor?: {
    id: number
    user_id: number
    name: string
    email: string | null
    grade?: string | null
    office?: string | null
    total_hours_assigned?: number
    professor_type_id?: number | null
  }
  student?: {
    id: number
    user_id: number
    name: string
    email: string | null
    student_number?: string
    major_id?: number | null
  }
}

export async function authLogin(payload: AuthLoginRequest): Promise<AuthLoginResponse> {
  return apiPost<AuthLoginResponse>("/auth/login", payload)
}

export async function adminLogout(): Promise<{ message: string }> {
  return apiPost<{ message: string }>("/auth/logout", {})
}

export async function fetchAdminDashboard(): Promise<AdminDashboardResponse> {
  return apiGet<AdminDashboardResponse>("/admin/dashboard")
}

export async function fetchProfessorsWorkload(): Promise<ProfessorWorkloadItem[]> {
  return apiGet<ProfessorWorkloadItem[]>("/professors/workload-summary")
}

// ========== USER INTERFACES & API ==========
export interface User {
  id: number
  name: string
  email: string
  type: "admin" | "professor" | "student"
  created_at?: string
  updated_at?: string
}

export async function fetchUsers(): Promise<User[]> {
  return apiGet<User[]>("/users")
}

export async function fetchUser(userId: number): Promise<User> {
  return apiGet<User>(`/users/${userId}`)
}

// ========== PROFESSOR INTERFACES & API ==========
export interface Professor {
  id: number
  user_id: number
  name: string
  email: string | null
  grade?: string
  office?: string
  hiring_date?: string
  total_hours_assigned: number
  professor_type?: {
    id: number
    name: string
    max_hours: number
    is_vacataire: boolean
    hourly_cost: number
  }
  created_at?: string
  updated_at?: string
}

export async function fetchProfessors(): Promise<Professor[]> {
  return apiGet<Professor[]>("/professors")
}

export async function fetchProfessor(professorId: number): Promise<Professor> {
  return apiGet<Professor>(`/professors/${professorId}`)
}

export async function fetchProfessorWorkload(professorId: number): Promise<any> {
  return apiGet<any>(`/professors/${professorId}/workload`)
}

// ========== STUDENT INTERFACES & API ==========
export interface Student {
  id: number
  user_id: number
  name: string
  email: string | null
  student_number: string
  major_id?: number
  major?: {
    id: number
    name: string
    code: string
  }
  enrollment_date?: string
  created_at?: string
  updated_at?: string
}

export async function fetchStudents(): Promise<Student[]> {
  return apiGet<Student[]>("/students")
}

export async function fetchStudent(studentId: number): Promise<Student> {
  return apiGet<Student>(`/students/${studentId}`)
}

export async function fetchStudentsByMajor(majorId: number): Promise<Student[]> {
  return apiGet<Student[]>(`/students/major/${majorId}`)
}

// ========== CLASSROOM INTERFACES & API ==========
export interface Classroom {
  id: number
  name: string
  capacity?: number
  building?: string
  equipment?: string
  created_by_admin_id?: number
  created_at?: string
  updated_at?: string
}

export interface CreateClassroomRequest {
  name: string
  capacity?: number
  building?: string
  equipment?: string
  admin_id?: number
}

export interface CreateClassroomResponse {
  message: string
  classroom: Classroom
}

export interface UpdateClassroomResponse {
  message: string
  classroom: Classroom
}

export async function fetchClassrooms(): Promise<Classroom[]> {
  return apiGet<Classroom[]>("/classrooms")
}

export async function fetchClassroom(classroomId: number): Promise<Classroom> {
  return apiGet<Classroom>(`/classrooms/${classroomId}`)
}

export async function createClassroom(
  payload: CreateClassroomRequest,
): Promise<CreateClassroomResponse> {
  return apiPost<CreateClassroomResponse>("/classrooms", payload)
}

export async function updateClassroom(
  classroomId: number,
  payload: Partial<CreateClassroomRequest>,
): Promise<UpdateClassroomResponse> {
  return apiPut<UpdateClassroomResponse>(`/classrooms/${classroomId}`, payload)
}

export async function deleteClassroom(classroomId: number): Promise<{ message: string }> {
  return apiDelete<{ message: string }>(`/classrooms/${classroomId}`)
}

export async function fetchClassroomsByBuilding(building: string): Promise<Classroom[]> {
  return apiGet<Classroom[]>(`/classrooms/building/${building}`)
}

export async function fetchClassroomsByCapacity(minCapacity: number): Promise<Classroom[]> {
  return apiGet<Classroom[]>(`/classrooms/capacity/${minCapacity}`)
}

export async function fetchAvailableClassrooms(): Promise<Classroom[]> {
  return apiGet<Classroom[]>("/classrooms/available")
}

// ========== MODULE INTERFACES & API ==========
export interface Module {
  id: number
  code: string
  name: string
  description?: string
  credits?: number
  major_id: number
  major?: {
    id: number
    name: string
    code: string
  }
  created_by_admin_id?: number
  created_at?: string
  updated_at?: string
}

export interface CreateModuleRequest {
  name: string
  code?: string
  description?: string
  credits?: number
  major_id: number
  created_by_admin_id?: number
}

export interface CreateModuleResponse {
  message: string
  module: Module
}

export interface UpdateModuleResponse {
  message: string
  module: Module
}

export async function fetchModules(): Promise<Module[]> {
  return apiGet<Module[]>("/modules")
}

export async function fetchModule(moduleId: number): Promise<Module> {
  return apiGet<Module>(`/modules/${moduleId}`)
}

export async function fetchModulesByMajor(majorId: number): Promise<Module[]> {
  const data = await apiGet<{ modules: Module[] }>(`/modules/major/${majorId}`)
  return data.modules
}

export async function fetchModuleElementsByModule(moduleId: number): Promise<any[]> {
  return apiGet<any[]>(`/modules/${moduleId}/elements`)
}

export async function createModule(payload: CreateModuleRequest): Promise<CreateModuleResponse> {
  return apiPost<CreateModuleResponse>("/modules", payload)
}

export async function updateModule(
  moduleId: number,
  payload: Partial<CreateModuleRequest>,
): Promise<UpdateModuleResponse> {
  return apiPut<UpdateModuleResponse>(`/modules/${moduleId}`, payload)
}

export async function deleteModule(moduleId: number): Promise<{ message: string }> {
  return apiDelete<{ message: string }>(`/modules/${moduleId}`)
}

// ========== MODULE ELEMENT INTERFACES & API ==========
export interface ModuleElement {
  id: number
  module_id: number
  element_id?: number
  cours_hours?: number
  td_hours?: number
  tp_hours?: number
  module?: Module
  element?: {
    id: number
    name: string
    code: string
  }
  created_at?: string
  updated_at?: string
}

export interface CreateModuleElementRequest {
  module_id: number
  element_id?: number | null
  cours_hours?: number
  td_hours?: number
  tp_hours?: number
  priority_level?: number
  preferred_time_slot?: "morning" | "afternoon" | "evening" | "any"
}

export interface CreateModuleElementResponse {
  message: string
  module_element: ModuleElement
}

export async function fetchModuleElements(): Promise<ModuleElement[]> {
  return apiGet<ModuleElement[]>("/module-elements")
}

export async function fetchModuleElement(moduleElementId: number): Promise<ModuleElement> {
  return apiGet<ModuleElement>(`/module-elements/${moduleElementId}`)
}

export async function createModuleElement(
  payload: CreateModuleElementRequest,
): Promise<CreateModuleElementResponse> {
  return apiPost<CreateModuleElementResponse>("/module-elements", payload)
}

export async function updateModuleElement(
  moduleElementId: number,
  payload: Partial<CreateModuleElementRequest>,
): Promise<CreateModuleElementResponse> {
  return apiPut<CreateModuleElementResponse>(`/module-elements/${moduleElementId}`, payload)
}

export async function deleteModuleElement(
  moduleElementId: number,
): Promise<{ message: string }> {
  return apiDelete<{ message: string }>(`/module-elements/${moduleElementId}`)
}

// ========== ELEMENT INTERFACES & API ==========
export interface Element {
  id: number
  code: string
  name: string
  description?: string
  created_at?: string
  updated_at?: string
}

export async function fetchElements(): Promise<Element[]> {
  return apiGet<Element[]>("/elements")
}

export interface CreateElementRequest {
  name: string
  code: string
  description?: string
}

export interface CreateElementResponse {
  message: string
  element: Element
}

export async function createElement(payload: CreateElementRequest): Promise<CreateElementResponse> {
  return apiPost<CreateElementResponse>("/elements", payload)
}

// ========== PROFESSOR TYPE INTERFACES & API ==========
export interface ProfessorType {
  id: number
  name: string
  max_hours: number
  cours_hours_weight?: number
  td_hours_weight?: number
  tp_hours_weight?: number
  hourly_cost?: number
  is_vacataire: boolean
  description?: string
  created_at?: string
  updated_at?: string
}

export interface CreateProfessorTypeRequest {
  name: string
  max_hours: number
  cours_hours_weight?: number
  td_hours_weight?: number
  tp_hours_weight?: number
  hourly_cost?: number
  is_vacataire?: boolean
  description?: string
  created_by_admin_id?: number
}

export interface CreateProfessorTypeResponse {
  message: string
  professor_type: ProfessorType
}

export interface UpdateProfessorTypeResponse {
  message: string
  professor_type: ProfessorType
}

async function apiPut<T>(path: string, body: any): Promise<T> {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    method: "PUT",
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...authHeaders(),
    },
    body: JSON.stringify(body),
  })

  if (!res.ok) {
    if (res.status === 401 && !path.includes("/login")) handleUnauthorized()
    const data = await res.json().catch(() => ({}))
    throw new ApiError(
      data.error || data.message || `API PUT ${path} failed: ${res.status} ${res.statusText}`,
      res.status,
      data
    )
  }

  return res.json() as Promise<T>
}

async function apiDelete<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    method: "DELETE",
    credentials: "include",
    headers: authHeaders(),
  })

  if (!res.ok) {
    if (res.status === 401 && !path.includes("/login")) handleUnauthorized()
    const data = await res.json().catch(() => ({}))
    throw new ApiError(
      data.error || data.message || `API DELETE ${path} failed: ${res.status} ${res.statusText}`,
      res.status,
      data
    )
  }

  return res.json() as Promise<T>
}

export async function fetchProfessorTypes(): Promise<ProfessorType[]> {
  return apiGet<ProfessorType[]>("/professor-types")
}

export async function fetchProfessorType(professorTypeId: number): Promise<ProfessorType> {
  return apiGet<ProfessorType>(`/professor-types/${professorTypeId}`)
}

export async function createProfessorType(payload: CreateProfessorTypeRequest): Promise<CreateProfessorTypeResponse> {
  return apiPost<CreateProfessorTypeResponse>("/professor-types", payload)
}

export async function updateProfessorType(professorTypeId: number, payload: Partial<CreateProfessorTypeRequest>): Promise<UpdateProfessorTypeResponse> {
  return apiPut<UpdateProfessorTypeResponse>(`/professor-types/${professorTypeId}`, payload)
}

export async function deleteProfessorType(professorTypeId: number): Promise<{ message: string }> {
  return apiDelete<{ message: string }>(`/professor-types/${professorTypeId}`)
}

// ========== MAJOR INTERFACES & API ==========
export interface Major {
  id: number
  name: string
  code?: string
  description?: string
  academic_year?: string
  semester?: number
  responsible_professor_id?: number | null
  created_by_admin_id?: number
  total_modules?: number
  total_students?: number
  created_at?: string
  updated_at?: string
}

export interface CreateMajorRequest {
  name: string
  description?: string
  academic_year?: string
  semester?: number
  responsible_professor_id?: number | null
  admin_id?: number
}

export interface CreateMajorResponse {
  message: string
  major: Major
}

export interface UpdateMajorResponse {
  message: string
  major: Major
}

export async function fetchMajors(): Promise<Major[]> {
  return apiGet<Major[]>("/majors")
}

export async function fetchMajor(majorId: number): Promise<Major> {
  return apiGet<Major>(`/majors/${majorId}`)
}

export async function createMajor(payload: CreateMajorRequest): Promise<CreateMajorResponse> {
  return apiPost<CreateMajorResponse>("/majors", payload)
}

export async function updateMajor(
  majorId: number,
  payload: Partial<CreateMajorRequest>,
): Promise<UpdateMajorResponse> {
  return apiPut<UpdateMajorResponse>(`/majors/${majorId}`, payload)
}

export async function deleteMajor(majorId: number): Promise<{ message: string }> {
  return apiDelete<{ message: string }>(`/majors/${majorId}`)
}

// ========== ACADEMIC SESSION INTERFACES & API ==========
export interface AcademicSession {
  id: number
  name: string
  academic_year: string
  start_date: string
  end_date: string
  is_active: boolean
  created_by_admin_id?: number
  created_at?: string
  updated_at?: string
}

export interface CreateAcademicSessionRequest {
  name: string
  academic_year?: string
  start_date?: string
  end_date?: string
  is_active?: boolean
  admin_id?: number
  send_notification?: boolean
}

export interface CreateAcademicSessionResponse {
  message: string
  academic_session: AcademicSession
}

export interface UpdateAcademicSessionResponse {
  message: string
  academic_session: AcademicSession
}

export async function fetchAcademicSessions(): Promise<AcademicSession[]> {
  return apiGet<AcademicSession[]>("/academic-sessions")
}

export async function fetchAcademicSession(sessionId: number): Promise<AcademicSession> {
  return apiGet<AcademicSession>(`/academic-sessions/${sessionId}`)
}

export async function fetchActiveAcademicSession(): Promise<AcademicSession> {
  return apiGet<AcademicSession>("/academic-sessions/active")
}

export async function createAcademicSession(
  payload: CreateAcademicSessionRequest,
): Promise<CreateAcademicSessionResponse> {
  return apiPost<CreateAcademicSessionResponse>("/academic-sessions", payload)
}

export async function updateAcademicSession(
  sessionId: number,
  payload: Partial<CreateAcademicSessionRequest>,
): Promise<UpdateAcademicSessionResponse> {
  return apiPut<UpdateAcademicSessionResponse>(`/academic-sessions/${sessionId}`, payload)
}

export async function deleteAcademicSession(sessionId: number): Promise<{ message: string }> {
  return apiDelete<{ message: string }>(`/academic-sessions/${sessionId}`)
}

// ========== TEACHING ASSIGNMENT INTERFACES & API ==========
export interface TeachingAssignment {
  id: number
  professor_id: number
  module_element_id: number
  type: "cours" | "td" | "tp"
  professor?: Professor
  module_element?: ModuleElement
  created_at?: string
  updated_at?: string
}

export async function fetchTeachingAssignments(): Promise<TeachingAssignment[]> {
  return apiGet<TeachingAssignment[]>("/teaching-assignments")
}

export async function fetchTeachingAssignment(assignmentId: number): Promise<TeachingAssignment> {
  return apiGet<TeachingAssignment>(`/teaching-assignments/${assignmentId}`)
}

export async function fetchProfessorAssignments(professorId: number): Promise<TeachingAssignment[]> {
  return apiGet<TeachingAssignment[]>(`/teaching-assignments/professors/${professorId}`)
}

export async function fetchModuleElementAssignments(moduleElementId: number): Promise<any> {
  return apiGet<any>(`/teaching-assignments/module-elements/${moduleElementId}`)
}

export async function fetchUnassignedModuleElements(): Promise<any[]> {
  return apiGet<any[]>("/teaching-assignments/unassigned")
}

export async function fetchAvailableProfessors(): Promise<any[]> {
  return apiGet<any[]>("/teaching-assignments/available-professors")
}

export async function fetchTeachingCostSummary(): Promise<any> {
  return apiGet<any>("/teaching-assignments/cost-summary")
}

// ========== PROFESSOR AVAILABILITY INTERFACES & API ==========
export interface ProfessorAvailability {
  id: number
  professor_id: number
  day_of_week?: number
  start_time?: string
  end_time?: string
  is_available: boolean
  created_at?: string
  updated_at?: string
}

export async function fetchProfessorAvailabilities(professorId: number): Promise<ProfessorAvailability[]> {
  return apiGet<ProfessorAvailability[]>(`/availabilities/professors/${professorId}`)
}

// ========== TIMETABLE GENERATION (OR-TOOLS) INTERFACES & API ==========
export interface TimetableGenerationRequest {
  id: number
  generation_id: string
  academic_session_id: number
  academic_session_name?: string
  selected_majors: string | number[]
  generation_mode: "full_generation" | "partial_generation" | "optimization"
  algorithm_choice: "or_tools" | "genetic_algorithm"
  priority_mode: "balance_workload" | "minimize_conflicts" | "cost_optimization"
  status: "pending" | "in_progress" | "completed" | "failed" | "cancelled"
  total_schedules_created?: number
  conflicts_resolved?: number
  unresolved_conflicts?: number
  success_rate?: number
  generation_time_seconds?: number
  initiated_by?: string
  started_at?: string
  completed_at?: string
  error_message?: string | null
  created_at?: string
  logs?: TimetableGenerationLog[]
}

export interface TimetableGenerationLog {
  id: number
  step_name: string
  step_status: "success" | "warning" | "error"
  message: string
  details?: any
  created_at: string
}

export interface CreateTimetableGenerationRequest {
  academic_session_id: number
  selected_majors?: string | number[]
  generation_mode?: "full_generation" | "partial_generation" | "optimization"
  algorithm_choice?: "or_tools" | "genetic_algorithm"
  priority_mode?: "balance_workload" | "minimize_conflicts" | "cost_optimization"
}

export interface CreateTimetableGenerationResponse {
  message: string
  request_id: number
  generation_id: string
  status: string
}

export interface TimetableSchedule {
  id: number
  generation_id: string
  module_element_id: number
  module_name?: string
  element_name?: string
  professor_id: number
  professor_name?: string
  classroom_id: number
  classroom_name?: string
  day_of_week: string
  start_time: string
  end_time: string
  subject_type: "cours" | "td" | "tp"
  student_group?: string
  is_locked: boolean
  created_at?: string
}

export interface TimetableConflict {
  id: number
  generation_id: string
  conflict_type: string
  description: string
  resolution_status: "pending" | "resolved" | "ignored"
  affected_schedules?: number[]
  created_at?: string
}

export interface TimetableStatistics {
  generation_id: string
  total_schedules: number
  total_conflicts: number
  resolved_conflicts: number
  unresolved_conflicts: number
  success_rate: number
  generation_time_seconds: number
  schedules_by_major?: Record<string, number>
  schedules_by_professor?: Record<string, number>
  schedules_by_classroom?: Record<string, number>
}

export interface ResolveConflictRequest {
  resolution_action: "swap" | "reschedule" | "ignore"
  new_schedule_id?: number
  new_time_slot?: {
    day_of_week: string
    start_time: string
    end_time: string
    classroom_id?: number
  }
  reason?: string
}

// API Functions for Timetable Generation
export async function fetchTimetableGenerationRequests(): Promise<TimetableGenerationRequest[]> {
  return apiGet<TimetableGenerationRequest[]>("/timetable-generation/requests")
}

export async function fetchTimetableGenerationRequest(requestId: number): Promise<TimetableGenerationRequest> {
  return apiGet<TimetableGenerationRequest>(`/timetable-generation/requests/${requestId}`)
}

export async function createTimetableGeneration(
  payload: CreateTimetableGenerationRequest
): Promise<CreateTimetableGenerationResponse> {
  return apiPost<CreateTimetableGenerationResponse>("/timetable-generation/requests", payload)
}

export async function cancelTimetableGeneration(requestId: number): Promise<{ message: string }> {
  return apiPost<{ message: string }>(`/timetable-generation/requests/${requestId}/cancel`, {})
}

export async function fetchTimetableSchedules(generationId: string): Promise<TimetableSchedule[]> {
  return apiGet<TimetableSchedule[]>(`/timetable-generation/${generationId}/schedules`)
}

export async function fetchTimetableConflicts(generationId: string): Promise<TimetableConflict[]> {
  return apiGet<TimetableConflict[]>(`/timetable-generation/${generationId}/conflicts`)
}

export async function fetchTimetableStatistics(generationId: string): Promise<TimetableStatistics> {
  return apiGet<TimetableStatistics>(`/timetable-generation/${generationId}/statistics`)
}

export async function publishTimetable(generationId: string): Promise<{ message: string }> {
  return apiPost<{ message: string }>(`/timetable-generation/${generationId}/publish`, {})
}

export async function updateTimetableSchedule(
  scheduleId: number,
  payload: Partial<{
    day_of_week: string
    start_time: string
    end_time: string
    classroom_id: number
    is_locked: boolean
  }>
): Promise<{ message: string; schedule: TimetableSchedule }> {
  return apiPut<{ message: string; schedule: TimetableSchedule }>(
    `/timetable-generation/schedules/${scheduleId}`,
    payload
  )
}

export async function deleteTimetableSchedule(scheduleId: number): Promise<{ message: string }> {
  return apiDelete<{ message: string }>(`/timetable-generation/schedules/${scheduleId}`)
}

export async function resolveTimetableConflict(
  conflictId: number,
  payload: ResolveConflictRequest
): Promise<{ message: string }> {
  return apiPost<{ message: string }>(`/timetable-generation/conflicts/${conflictId}/resolve`, payload)
}

// ========== SCHEDULING CONSTRAINTS INTERFACES & API ==========
export interface SchedulingConstraint {
  id: number
  constraint_type: "global" | "professor" | "classroom" | "student_group"
  name: string
  description?: string
  working_days?: string[]
  time_slot_start?: string
  time_slot_end?: string
  break_time_start?: string
  break_time_end?: string
  session_duration_options?: number[]
  max_daily_hours_student?: number
  min_break_between_sessions?: number
  rules?: any
  is_active: boolean
  priority?: number
  created_at?: string
}

export interface CreateSchedulingConstraintRequest {
  constraint_type: "global" | "professor" | "classroom" | "student_group"
  name: string
  description?: string
  working_days?: string[]
  time_slot_start?: string
  time_slot_end?: string
  break_time_start?: string
  break_time_end?: string
  session_duration_options?: number[]
  max_daily_hours_student?: number
  min_break_between_sessions?: number
  rules?: any
  is_active?: boolean
  priority?: number
}

export async function fetchSchedulingConstraints(): Promise<SchedulingConstraint[]> {
  return apiGet<SchedulingConstraint[]>("/scheduling-constraints")
}

export async function fetchSchedulingConstraint(constraintId: number): Promise<SchedulingConstraint> {
  return apiGet<SchedulingConstraint>(`/scheduling-constraints/${constraintId}`)
}

export async function createSchedulingConstraint(
  payload: CreateSchedulingConstraintRequest
): Promise<{ message: string; constraint_id: number }> {
  return apiPost<{ message: string; constraint_id: number }>("/scheduling-constraints", payload)
}

export async function updateSchedulingConstraint(
  constraintId: number,
  payload: Partial<CreateSchedulingConstraintRequest>
): Promise<{ message: string; constraint: SchedulingConstraint }> {
  return apiPut<{ message: string; constraint: SchedulingConstraint }>(
    `/scheduling-constraints/${constraintId}`,
    payload
  )
}

export async function deleteSchedulingConstraint(constraintId: number): Promise<{ message: string }> {
  return apiDelete<{ message: string }>(`/scheduling-constraints/${constraintId}`)
}

// ==================== Additional helper functions for compatibility ====================

// Student CRUD functions
export interface CreateStudentData {
  first_name: string
  last_name: string
  email: string
  student_number?: string
  major_id: number
  created_by_admin_id?: number
  academic_session_id?: number
  send_welcome_email?: boolean
  auto_enroll?: boolean
}

export async function createStudent(data: CreateStudentData) {
  return apiPost('/students', data)
}

export interface UpdateStudentData {
  first_name?: string
  last_name?: string
  name?: string
  email?: string
  student_number?: string
  major_id?: number
  re_enroll?: boolean
}

export async function updateStudent(studentId: number, data: UpdateStudentData) {
  return apiPut(`/students/${studentId}`, data)
}

export async function deleteStudent(studentId: number) {
  return apiDelete(`/students/${studentId}`)
}



// ========== PROFESSOR DASHBOARD INTERFACES & API ==========
export interface ProfessorModuleAssignment {
  assignment_id: number
  type: string
  hours: number
  module: {
    id: number
    code: string
    name: string
    description?: string
    credits?: number
  }
  major: {
    id: number
    name: string
    academic_year?: string
    semester?: number
  } | null
  element: {
    id: number
    code: string
    name: string
    description?: string
  } | null
}

export interface ProfessorStats {
  cours: number
  td: number
  tp: number
  total: number
  target: number
}

export async function fetchProfessorStats(professorId: number): Promise<ProfessorStats> {
  return apiGet(`/professor-dashboard/${professorId}/stats`)
}

export async function fetchProfessorModules(professorId: number): Promise<ProfessorModuleAssignment[]> {
  return apiGet<ProfessorModuleAssignment[]>(`/professor-dashboard/${professorId}/modules`)
}

// Professor CRUD functions
export interface CreateProfessorData {
  first_name: string
  last_name: string
  email: string
  professor_type_id: number
  grade?: string
  office?: string
  hiring_date?: string
  created_by_admin_id?: number
}

export async function createProfessor(data: CreateProfessorData) {
  return apiPost('/professors', data)
}

export interface UpdateProfessorData {
  name?: string
  email?: string
  grade?: string
  office?: string
  hiring_date?: string
  professor_type_id?: number
}

export async function updateProfessor(professorId: number, data: UpdateProfessorData) {
  return apiPut(`/professors/${professorId}`, data)
}

export async function deleteProfessor(professorId: number) {
  return apiDelete(`/professors/${professorId}`)
}

// Helper functions using apiGet for consistency
export async function getAllStudents() {
  return apiGet('/students')
}

export async function getAllMajors() {
  return apiGet('/majors')
}

export async function getAllProfessorTypes() {
  return apiGet('/professor-types')
}

export async function getAllProfessors() {
  return apiGet('/professors')
}
