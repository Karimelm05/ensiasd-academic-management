// Mock data for the application

export type UserRole = "admin" | "professor" | "student"
export type ProfessorType = "vacataire" | "assistant" | "permanent"
export type SessionType = "cours" | "td" | "tp" | "exam" | "event"

export interface User {
  id: string
  name: string
  email: string
  role: UserRole
  avatar?: string
  department?: string
  professorType?: ProfessorType
  maxHours?: number
  currentHours?: number
  hourlyCost?: number
}

export interface Module {
  id: string
  name: string
  code: string
  department: string
  totalHours: number
  professorId?: string
}

export interface Room {
  id: string
  name: string
  capacity: number
  type: "amphitheater" | "classroom" | "lab" | "meeting"
  building: string
  floor: number
  equipment: string[]
}

export interface Session {
  id: string
  moduleId: string
  moduleName: string
  type: SessionType
  professorId: string
  professorName: string
  roomId: string
  roomName: string
  groupName: string
  date: string
  startTime: string
  endTime: string
  duration: number
  status: "scheduled" | "conflict" | "pending" | "cancelled"
  conflictReason?: string
}

export interface Notification {
  id: string
  title: string
  message: string
  type: "info" | "warning" | "error" | "success"
  timestamp: string
  read: boolean
}

export interface LogEntry {
  id: string
  action: string
  user: string
  timestamp: string
  details: string
  type: "info" | "warning" | "error"
}

// Mock Users
export const mockUsers: User[] = [
  { id: "1", name: "Admin Principal", email: "admin@univ.edu", role: "admin", department: "Administration" },
  {
    id: "2",
    name: "Dr. Ahmed Benali",
    email: "ahmed.benali@univ.edu",
    role: "professor",
    department: "Computer Science",
    professorType: "permanent",
    maxHours: 20,
    currentHours: 16,
    hourlyCost: 45,
  },
  {
    id: "3",
    name: "Dr. Sarah Mansouri",
    email: "sarah.mansouri@univ.edu",
    role: "professor",
    department: "Mathematics",
    professorType: "permanent",
    maxHours: 20,
    currentHours: 18,
    hourlyCost: 45,
  },
  {
    id: "4",
    name: "Mr. Karim Hadj",
    email: "karim.hadj@univ.edu",
    role: "professor",
    department: "Computer Science",
    professorType: "assistant",
    maxHours: 10,
    currentHours: 8,
    hourlyCost: 35,
  },
  {
    id: "5",
    name: "Mrs. Fatima Zeroual",
    email: "fatima.zeroual@univ.edu",
    role: "professor",
    department: "Physics",
    professorType: "vacataire",
    maxHours: 6,
    currentHours: 6,
    hourlyCost: 25,
  },
  { id: "6", name: "Mohamed Cherif", email: "mohamed.cherif@univ.edu", role: "student", department: "Computer Science L3" },
  { id: "7", name: "Amina Boudiaf", email: "amina.boudiaf@univ.edu", role: "student", department: "Computer Science L3" },
]

// Mock Modules
export const mockModules: Module[] = [
  {
    id: "m1",
    name: "Advanced Programming",
    code: "INF301",
    department: "Computer Science",
    totalHours: 42,
    professorId: "2",
  },
  { id: "m2", name: "Databases", code: "INF302", department: "Computer Science", totalHours: 36, professorId: "4" },
  {
    id: "m3",
    name: "Numerical Analysis",
    code: "MAT301",
    department: "Mathematics",
    totalHours: 30,
    professorId: "3",
  },
  { id: "m4", name: "Quantum Physics", code: "PHY301", department: "Physics", totalHours: 24, professorId: "5" },
  {
    id: "m5",
    name: "Artificial Intelligence",
    code: "INF401",
    department: "Computer Science",
    totalHours: 48,
    professorId: "2",
  },
  { id: "m6", name: "Computer Networks", code: "INF303", department: "Computer Science", totalHours: 36 },
]

// Mock Rooms
export const mockRooms: Room[] = [
  {
    id: "r1",
    name: "Amphi A",
    capacity: 200,
    type: "amphitheater",
    building: "Main Building",
    floor: 0,
    equipment: ["Projector", "Microphone", "Air conditioning"],
  },
  {
    id: "r2",
    name: "Room 101",
    capacity: 40,
    type: "classroom",
    building: "Building A",
    floor: 1,
    equipment: ["Projector", "Whiteboard"],
  },
  {
    id: "r3",
    name: "Lab Info 1",
    capacity: 25,
    type: "lab",
    building: "Building B",
    floor: 2,
    equipment: ["Computers", "Projector", "Air conditioning"],
  },
  {
    id: "r4",
    name: "Lab Info 2",
    capacity: 25,
    type: "lab",
    building: "Building B",
    floor: 2,
    equipment: ["Computers", "Projector"],
  },
  {
    id: "r5",
    name: "Meeting Room",
    capacity: 15,
    type: "meeting",
    building: "Administration",
    floor: 1,
    equipment: ["Video conferencing", "Board"],
  },
]

// Mock Sessions for the current week
export const mockSessions: Session[] = [
  {
    id: "s1",
    moduleId: "m1",
    moduleName: "Advanced Programming",
    type: "cours",
    professorId: "2",
    professorName: "Dr. Ahmed Benali",
    roomId: "r1",
    roomName: "Amphi A",
    groupName: "L3 Info",
    date: "2025-01-06",
    startTime: "08:00",
    endTime: "10:00",
    duration: 2,
    status: "scheduled",
  },
  {
    id: "s2",
    moduleId: "m1",
    moduleName: "Advanced Programming",
    type: "tp",
    professorId: "2",
    professorName: "Dr. Ahmed Benali",
    roomId: "r3",
    roomName: "Lab Info 1",
    groupName: "L3 Info G1",
    date: "2025-01-06",
    startTime: "10:30",
    endTime: "12:30",
    duration: 2,
    status: "scheduled",
  },
  {
    id: "s3",
    moduleId: "m2",
    moduleName: "Databases",
    type: "cours",
    professorId: "4",
    professorName: "Mr. Karim Hadj",
    roomId: "r2",
    roomName: "Room 101",
    groupName: "L3 Info",
    date: "2025-01-06",
    startTime: "14:00",
    endTime: "16:00",
    duration: 2,
    status: "scheduled",
  },
  {
    id: "s4",
    moduleId: "m3",
    moduleName: "Numerical Analysis",
    type: "td",
    professorId: "3",
    professorName: "Dr. Sarah Mansouri",
    roomId: "r2",
    roomName: "Room 101",
    groupName: "L3 Info",
    date: "2025-01-07",
    startTime: "08:00",
    endTime: "09:30",
    duration: 1.5,
    status: "scheduled",
  },
  {
    id: "s5",
    moduleId: "m5",
    moduleName: "Artificial Intelligence",
    type: "cours",
    professorId: "2",
    professorName: "Dr. Ahmed Benali",
    roomId: "r1",
    roomName: "Amphi A",
    groupName: "M1 Info",
    date: "2025-01-07",
    startTime: "10:00",
    endTime: "12:00",
    duration: 2,
    status: "scheduled",
  },
  {
    id: "s6",
    moduleId: "m4",
    moduleName: "Quantum Physics",
    type: "cours",
    professorId: "5",
    professorName: "Mrs. Fatima Zeroual",
    roomId: "r2",
    roomName: "Room 101",
    groupName: "L3 Physics",
    date: "2025-01-07",
    startTime: "14:00",
    endTime: "16:00",
    duration: 2,
    status: "conflict",
    conflictReason: "Hour quota exceeded",
  },
  {
    id: "s7",
    moduleId: "m2",
    moduleName: "Databases",
    type: "tp",
    professorId: "4",
    professorName: "Mr. Karim Hadj",
    roomId: "r4",
    roomName: "Lab Info 2",
    groupName: "L3 Info G2",
    date: "2025-01-08",
    startTime: "08:00",
    endTime: "10:00",
    duration: 2,
    status: "scheduled",
  },
  {
    id: "s8",
    moduleId: "m1",
    moduleName: "Advanced Programming",
    type: "exam",
    professorId: "2",
    professorName: "Dr. Ahmed Benali",
    roomId: "r1",
    roomName: "Amphi A",
    groupName: "L3 Info",
    date: "2025-01-10",
    startTime: "09:00",
    endTime: "11:00",
    duration: 2,
    status: "pending",
  },
  {
    id: "s9",
    moduleId: "m5",
    moduleName: "Artificial Intelligence",
    type: "tp",
    professorId: "2",
    professorName: "Dr. Ahmed Benali",
    roomId: "r3",
    roomName: "Lab Info 1",
    groupName: "M1 Info",
    date: "2025-01-08",
    startTime: "14:00",
    endTime: "17:00",
    duration: 3,
    status: "scheduled",
  },
  {
    id: "s10",
    moduleId: "m3",
    moduleName: "Numerical Analysis",
    type: "exam",
    professorId: "3",
    professorName: "Dr. Sarah Mansouri",
    roomId: "r1",
    roomName: "Amphi A",
    groupName: "L3 Math",
    date: "2025-01-11",
    startTime: "08:00",
    endTime: "10:00",
    duration: 2,
    status: "pending",
  },
]

// Mock Notifications
export const mockNotifications: Notification[] = [
  {
    id: "n1",
    title: "Room change",
    message: "The lab session of 08/01 moved to Lab Info 2",
    type: "info",
    timestamp: "2025-01-05T10:30:00",
    read: false,
  },
  {
    id: "n2",
    title: "Conflict detected",
    message: "Prof. Zeroual is over the weekly hour quota",
    type: "warning",
    timestamp: "2025-01-05T09:15:00",
    read: false,
  },
  {
    id: "n3",
    title: "Exam scheduled",
    message: "Advanced Programming exam on 10/01 at 9:00",
    type: "info",
    timestamp: "2025-01-04T14:00:00",
    read: true,
  },
  {
    id: "n4",
    title: "New assignment",
    message: "Module INF303 needs a professor",
    type: "warning",
    timestamp: "2025-01-03T11:00:00",
    read: true,
  },
]

// Mock Logs
export const mockLogs: LogEntry[] = [
  {
    id: "l1",
    action: "Session created",
    user: "Admin Principal",
    timestamp: "2025-01-05T10:30:00",
    details: "Advanced Programming lab session created",
    type: "info",
  },
  {
    id: "l2",
    action: "Timetable change",
    user: "Admin Principal",
    timestamp: "2025-01-05T09:15:00",
    details: "Room change for INF302",
    type: "info",
  },
  {
    id: "l3",
    action: "Quota alert",
    user: "System",
    timestamp: "2025-01-05T08:00:00",
    details: "Prof. Zeroual: hour quota reached",
    type: "warning",
  },
  {
    id: "l4",
    action: "Login",
    user: "Dr. Ahmed Benali",
    timestamp: "2025-01-04T14:22:00",
    details: "Login successful",
    type: "info",
  },
  {
    id: "l5",
    action: "System error",
    user: "System",
    timestamp: "2025-01-04T12:00:00",
    details: "Automatic generation failed: unresolved conflict",
    type: "error",
  },
]

export const weekDays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
export const timeSlots = [
  "08:00",
  "09:00",
  "10:00",
  "11:00",
  "12:00",
  "13:00",
  "14:00",
  "15:00",
  "16:00",
  "17:00",
  "18:00",
]

export function getSessionTypeColor(type: SessionType): string {
  const colors = {
    cours: "bg-blue-500",
    td: "bg-violet-500",
    tp: "bg-emerald-500",
    exam: "bg-red-500",
    event: "bg-amber-500",
  }
  return colors[type] || "bg-gray-500"
}

export function getSessionTypeBadgeColor(type: SessionType): string {
  const colors = {
    cours: "bg-blue-100 text-blue-700 border-blue-200",
    td: "bg-violet-100 text-violet-700 border-violet-200",
    tp: "bg-emerald-100 text-emerald-700 border-emerald-200",
    exam: "bg-red-100 text-red-700 border-red-200",
    event: "bg-amber-100 text-amber-700 border-amber-200",
  }
  return colors[type] || "bg-gray-100 text-gray-700"
}

export function formatSessionType(type: SessionType): string {
  const labels = {
    cours: "Lecture",
    td: "Tutorial",
    tp: "Lab",
    exam: "Exam",
    event: "Event",
  }
  return labels[type] || type
}

export function getProfessorTypeLabel(type: ProfessorType): string {
  const labels = {
    vacataire: "Adjunct",
    assistant: "Assistant",
    permanent: "Permanent",
  }
  return labels[type] || type
}

export function getProfessorTypeBadge(type: ProfessorType): string {
  const colors = {
    vacataire: "bg-amber-100 text-amber-700 border-amber-200",
    assistant: "bg-cyan-100 text-cyan-700 border-cyan-200",
    permanent: "bg-emerald-100 text-emerald-700 border-emerald-200",
  }
  return colors[type] || "bg-gray-100 text-gray-700"
}
