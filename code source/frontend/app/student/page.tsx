"use client"

import { useState, useEffect } from "react"
import { DashboardHeader } from "@/components/dashboard-header"
import { StatCard } from "@/components/stat-card"
import { ScheduleCalendar } from "@/components/schedule-calendar"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Calendar, BookOpen, Clock, MapPin, GraduationCap, AlertCircle, Loader2 } from "lucide-react"
import { getSessionTypeBadgeColor, formatSessionType, type Session } from "@/lib/data"
import axios from "@/lib/axios"
import { toast } from "@/hooks/use-toast"

interface ApiSession {
  id: number
  date: string
  start_time: string
  end_time: string
  session_type: string
  module_name: string
  module_code: string
  classroom_name: string
  professor_name: string
  group_name: string
  status: string
}

export default function StudentDashboard() {
  const [studentName, setStudentName] = useState("Student")
  const [studentId, setStudentId] = useState<number | null>(null)
  const [sessions, setSessions] = useState<Session[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (typeof window !== "undefined") {
      const stored = localStorage.getItem("student")
      if (stored) {
        try {
          const parsed = JSON.parse(stored)
          setStudentName(parsed.name || "Student")
          setStudentId(parsed.id)
          if (parsed.id) {
            fetchSchedules(parsed.id)
          }
        } catch (e) {
          console.error("Error parsing student data", e)
        }
      }
    }
  }, [])

  const fetchSchedules = async (stuId: number) => {
    try {
      setLoading(true)
      const response = await axios.get(`/timetable-generation/schedules/student/${stuId}`)
      const apiSessions: ApiSession[] = response.data.schedules || []
      
      const transformedSessions: Session[] = apiSessions.map(s => ({
        id: s.id.toString(),
        moduleId: s.id.toString(),
        moduleName: s.module_name || "Unknown Module",
        type: s.session_type as any,
        professorId: "",
        professorName: s.professor_name || "TBD",
        roomId: s.classroom_name || "",
        roomName: s.classroom_name || "TBD",
        groupName: s.group_name || "All",
        date: s.date,
        startTime: s.start_time,
        endTime: s.end_time,
        duration: 2,
        status: s.status === "confirmed" || s.status === "published" ? "scheduled" : "pending"
      }))
      
      setSessions(transformedSessions)
    } catch (error: any) {
      toast({
        title: "Error",
        description: error.response?.data?.error || "Failed to fetch schedules",
        variant: "destructive"
      })
      setSessions([])
    } finally {
      setLoading(false)
    }
  }

  const upcomingExams = sessions.filter((s) => s.type === "exam")
  const today = new Date().toISOString().split('T')[0]
  const todaySessions = sessions.filter((s) => s.date === today)
  
  const now = new Date()
  const currentDay = now.getDay()
  const diff = currentDay === 0 ? -6 : 1 - currentDay
  const monday = new Date(now)
  monday.setDate(now.getDate() + diff)
  monday.setHours(0, 0, 0, 0)
  const sunday = new Date(monday)
  sunday.setDate(monday.getDate() + 6)
  sunday.setHours(23, 59, 59, 999)
  
  const sessionsThisWeek = sessions.filter(s => {
    const sessionDate = new Date(s.date)
    return sessionDate >= monday && sessionDate <= sunday
  }).length

  return (
    <div className="min-h-screen">
      <DashboardHeader
        title="Student Dashboard"
        subtitle={`Welcome, ${studentName}`}
      />

      <div className="mx-auto w-full max-w-[1600px] p-4 lg:p-6 space-y-6">
        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard
            title="Courses Today"
            value={todaySessions.length}
            subtitle="scheduled sessions"
            icon={Calendar}
            variant="primary"
          />
          <StatCard
            title="This Week"
            value={sessionsThisWeek}
            subtitle="Lectures, tutorials, labs"
            icon={BookOpen}
            variant="success"
          />
          <StatCard
            title="Upcoming Exams"
            value={upcomingExams.length}
            subtitle="this period"
            icon={GraduationCap}
            variant="warning"
          />
          <StatCard
            title="Total Sessions"
            value={sessions.length}
            subtitle="this semester"
            icon={Clock}
            variant="default"
          />
        </div>

        {/* Today's Schedule */}
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base flex items-center gap-2">
              <Calendar className="size-4 text-muted-foreground" strokeWidth={1.5} aria-hidden="true" />
              Timetable - Today
            </CardTitle>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="flex items-center justify-center py-8">
                <Loader2 className="w-6 h-6 animate-spin text-primary" />
              </div>
            ) : todaySessions.length > 0 ? (
              <div className="space-y-3">
                {todaySessions.map((session) => (
                  <div
                    key={session.id}
                    className="flex items-center gap-4 p-4 rounded-lg border hover:bg-muted/30 transition-colors"
                  >
                    <div className="text-center min-w-16">
                      <p className="text-lg font-bold">{session.startTime}</p>
                      <p className="text-xs text-muted-foreground">{session.endTime}</p>
                    </div>
                    <div
                      className="w-1 h-12 rounded-full"
                      style={{
                        backgroundColor:
                          session.type === "cours"
                            ? "#3b82f6"
                            : session.type === "tp"
                              ? "#059669"
                              : session.type === "td"
                                ? "#8b5cf6"
                                : "#f59e0b",
                      }}
                    />
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-1">
                        <Badge className={getSessionTypeBadgeColor(session.type)}>
                          {formatSessionType(session.type)}
                        </Badge>
                        <span className="font-medium">{session.moduleName}</span>
                      </div>
                      <div className="flex items-center gap-4 text-sm text-muted-foreground">
                        <span className="flex items-center gap-1">
                          <MapPin className="w-3 h-3" />
                          {session.roomName}
                        </span>
                        <span>{session.professorName}</span>
                      </div>
                    </div>
                    <Badge variant="outline">{session.duration}h</Badge>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8 text-muted-foreground">
                <Calendar className="w-12 h-12 mx-auto mb-2 opacity-50" />
                <p>No courses scheduled today</p>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Upcoming Exams Alert */}
        {!loading && upcomingExams.length > 0 && (
          <Card className="border-red-200">
            <CardHeader className="pb-3">
              <CardTitle className="text-base flex items-center gap-2 text-red-700">
                <AlertCircle className="w-5 h-5" />
                Upcoming Exams
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                {upcomingExams.map((exam) => (
                  <div key={exam.id} className="flex items-center justify-between gap-3 p-3 rounded-lg border">
                    <div>
                      <p className="font-medium">{exam.moduleName}</p>
                      <p className="text-sm text-muted-foreground">
                        {exam.roomName} • {exam.professorName}
                      </p>
                    </div>
                    <div className="text-right">
                      <p className="font-medium text-red-700">
                        {new Date(exam.date).toLocaleDateString("en-US", {
                          weekday: "short",
                          day: "numeric",
                          month: "short",
                        })}
                      </p>
                      <p className="text-sm text-muted-foreground">
                        {exam.startTime} - {exam.endTime}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        )}

        {/* Main Content Grid */}
        {loading ? (
          <Card>
            <CardContent className="py-12 flex items-center justify-center">
              <Loader2 className="w-8 h-8 animate-spin text-primary" />
            </CardContent>
          </Card>
        ) : (
          <div className="grid grid-cols-1 xl:grid-cols-1 gap-6 min-w-0">
            <div className="min-w-0 overflow-x-auto xl:col-span-1">
              <ScheduleCalendar sessions={sessions} showConflicts={false} />
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
