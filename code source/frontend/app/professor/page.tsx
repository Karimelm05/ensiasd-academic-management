"use client"

import { useEffect, useState } from "react"
import { fetchProfessorStats, ProfessorStats } from "@/lib/api"
import { DashboardHeader } from "@/components/dashboard-header"
import { StatCard } from "@/components/stat-card"
import { ProfessorScheduleCalendar } from "@/components/professor-schedule-calendar"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { Calendar, Clock, BookOpen, MapPin, AlertTriangle, TrendingUp, Loader2 } from "lucide-react"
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
  group_name: string
  status: string
}

export default function ProfessorDashboard() {
  const [professorName, setProfessorName] = useState("")
  const [professorId, setProfessorId] = useState<number | null>(null)
  const [stats, setStats] = useState<ProfessorStats | null>(null)
  const [sessions, setSessions] = useState<Session[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    try {
      const professorStr = localStorage.getItem("professor")
      if (professorStr) {
        const professor = JSON.parse(professorStr)
        setProfessorName(professor.name || "")
        setProfessorId(professor.id)

        if (professor.id) {
          fetchProfessorStats(professor.id).then(setStats).catch(console.error)
          fetchSchedules(professor.id)
        }
      }
    } catch (e) {
      console.error(e)
    }
  }, [])

  const fetchSchedules = async (profId: number) => {
    try {
      setLoading(true)
      const response = await axios.get(`/timetable-generation/schedules/professor/${profId}`)
      const apiSessions: ApiSession[] = response.data.schedules || []
      
      // Transform API sessions to calendar format
      const transformedSessions: Session[] = apiSessions.map(s => ({
        id: s.id.toString(),
        moduleId: s.id.toString(),
        moduleName: s.module_name || "Unknown Module",
        type: s.session_type as any,
        professorId: profId.toString(),
        professorName: "You",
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

  // Count unique modules from sessions
  const myModules = sessions.length > 0 
    ? [...new Set(sessions.map(s => s.moduleName))].length 
    : 0

  // Calculate stats for card
  const currentHours = stats ? stats.total : 0
  const maxHours = stats ? stats.target : 20
  const percentage = maxHours > 0 ? (currentHours / maxHours) * 100 : 0

  // Get upcoming sessions (next 3 sessions)
  const upcomingSessions = sessions
    .filter((s) => new Date(s.date) >= new Date())
    .sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime())
    .slice(0, 3)

  // Count sessions this week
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
        title="Professor Dashboard"
        subtitle={`Welcome, ${professorName || "Professor"}`}
      />

      <div className="mx-auto w-full max-w-[1600px] p-4 lg:p-6 space-y-6">
        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard
            title="My Modules"
            value={myModules}
            subtitle="this semester"
            icon={BookOpen}
            variant="primary"
          />
          <StatCard
            title="Sessions this week"
            value={sessionsThisWeek}
            subtitle="Lectures, Tutorials, Labs"
            icon={Calendar}
            variant="success"
          />
          <StatCard
            title="Hours Completed"
            value={`${currentHours}h`}
            subtitle={`out of ${maxHours}h max`}
            icon={Clock}
            variant={percentage >= 80 ? "warning" : "default"}
          />
          <StatCard
            title="Total Sessions"
            value={sessions.length}
            subtitle="this semester"
            icon={TrendingUp}
            variant="default"
          />
        </div>

        {/* Workload Progress */}
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base flex flex-wrap items-center justify-between gap-2">
              My Workload
              <Badge variant="outline" className="text-muted-foreground">
                Standard Load (20h)
              </Badge>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-center justify-between text-sm">
                <span className="text-muted-foreground">Progress</span>
                <span className="font-medium">
                  {currentHours}h / {maxHours}h ({percentage}%)
                </span>
              </div>
              <Progress
                aria-label="My Workload"
                value={Math.min(percentage, 100)}
                className={percentage > 100 ? "[&>div]:bg-red-500" : percentage >= 80 ? "[&>div]:bg-amber-500" : ""}
              />

              <div className="grid grid-cols-3 gap-2 sm:gap-4 pt-2">
                <div className="text-center p-3 rounded-lg bg-muted/60">
                  <p className="text-2xl font-semibold tabular-nums">{stats?.cours || 0}h</p>
                  <p className="flex items-center justify-center gap-1.5 text-xs text-muted-foreground">
                    <span className="size-2 shrink-0 rounded-full bg-blue-500" aria-hidden="true" />Lectures</p>
                </div>
                <div className="text-center p-3 rounded-lg bg-muted/60">
                  <p className="text-2xl font-semibold tabular-nums">{stats?.td || 0}h</p>
                  <p className="flex items-center justify-center gap-1.5 text-xs text-muted-foreground">
                    <span className="size-2 shrink-0 rounded-full bg-violet-500" aria-hidden="true" />Tutorials (×1.5)</p>
                </div>
                <div className="text-center p-3 rounded-lg bg-muted/60">
                  <p className="text-2xl font-semibold tabular-nums">{stats?.tp || 0}h</p>
                  <p className="flex items-center justify-center gap-1.5 text-xs text-muted-foreground">
                    <span className="size-2 shrink-0 rounded-full bg-emerald-500" aria-hidden="true" />Labs</p>
                </div>
              </div>

              {percentage >= 80 && (
                <div
                  className={`flex items-center gap-2 p-3 border rounded-lg text-sm ${
                    percentage > 100 ? "bg-red-50 border-red-200 text-red-700" : "bg-amber-50 border-amber-200 text-amber-700"
                  }`}
                >
                  <AlertTriangle className="w-4 h-4" />
                  {percentage > 100 ? "You are over your weekly hour limit" : "You are approaching your weekly hour limit"}
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Upcoming Sessions */}
        <div className="grid grid-cols-1 gap-6">
          <div className="lg:col-span-2">
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-base">Upcoming Sessions</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {loading ? (
                  <div className="flex items-center justify-center py-8">
                    <Loader2 className="w-6 h-6 animate-spin text-primary" />
                  </div>
                ) : upcomingSessions.length > 0 ? (
                  upcomingSessions.map((session) => (
                    <div
                      key={session.id}
                      className="flex items-center justify-between p-4 rounded-lg border hover:bg-muted/30 transition-colors"
                    >
                      <div className="flex items-center gap-4">
                        <div
                          className={`w-1 h-12 rounded-full`}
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
                        <div>
                          <div className="flex items-center gap-2 mb-1">
                            <Badge className={getSessionTypeBadgeColor(session.type)}>
                              {formatSessionType(session.type)}
                            </Badge>
                            <span className="font-medium">{session.moduleName}</span>
                          </div>
                          <div className="flex items-center gap-3 text-sm text-muted-foreground">
                            <span className="flex items-center gap-1">
                              <MapPin className="w-3 h-3" />
                              {session.roomName}
                            </span>
                            <span>{session.groupName}</span>
                          </div>
                        </div>
                      </div>
                      <div className="text-right">
                        <p className="font-medium">
                          {new Date(session.date).toLocaleDateString("en-US", {
                            weekday: "short",
                            day: "numeric",
                            month: "short",
                          })}
                        </p>
                        <p className="text-sm text-muted-foreground">
                          {session.startTime} - {session.endTime}
                        </p>
                      </div>
                    </div>
                  ))
                ) : (
                  <p className="text-center py-8 text-muted-foreground">No upcoming sessions</p>
                )}
              </CardContent>
            </Card>
          </div>
        </div>

        {/* Full Calendar */}
        {loading ? (
          <Card>
            <CardContent className="py-12 flex items-center justify-center">
              <Loader2 className="w-8 h-8 animate-spin text-primary" />
            </CardContent>
          </Card>
        ) : (
          <ProfessorScheduleCalendar sessions={sessions} />
        )}
      </div>
    </div>
  )
}
