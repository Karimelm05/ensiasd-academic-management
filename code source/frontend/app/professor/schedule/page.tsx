"use client"

import { DashboardHeader } from "@/components/dashboard-header"
import { ProfessorScheduleCalendar } from "@/components/professor-schedule-calendar"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Download, Printer, Loader2 } from "lucide-react"
import { getSessionTypeBadgeColor, formatSessionType } from "@/lib/data"
import { useState, useEffect } from "react"
import axios from "@/lib/axios"
import { toast } from "@/hooks/use-toast"

interface Session {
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

export default function ProfessorSchedulePage() {
  const [filterType, setFilterType] = useState("all")
  const [sessions, setSessions] = useState<Session[]>([])
  const [loading, setLoading] = useState(true)
  const [professorId, setProfessorId] = useState<number | null>(null)

  useEffect(() => {
    // Get professor ID from localStorage
    const storedProfessor = localStorage.getItem('professor')
    if (storedProfessor) {
      try {
        const professor = JSON.parse(storedProfessor)
        setProfessorId(professor.id)
      } catch (error) {
        console.error('Failed to parse professor data:', error)
      }
    }
  }, [])

  useEffect(() => {
    if (professorId) {
      fetchSchedules()
    }
  }, [professorId])

  const fetchSchedules = async () => {
    try {
      setLoading(true)
      const response = await axios.get(`/timetable-generation/schedules/professor/${professorId}`)
      setSessions(response.data.schedules || [])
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

  const filteredSessions = filterType === "all" 
    ? sessions 
    : sessions.filter((s) => s.session_type === filterType)

  // Convert to calendar format
  const calendarSessions = filteredSessions.map(s => ({
    id: s.id.toString(),
    moduleId: s.id.toString(),
    moduleName: s.module_name || "Unknown Module",
    type: s.session_type as any,
    professorId: professorId?.toString() || "",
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

  return (
    <div className="min-h-screen">
      <DashboardHeader title="My Timetable" subtitle="View all your scheduled sessions" />

      <div className="p-6 space-y-6">
        {/* Actions */}
        <div className="flex flex-col sm:flex-row gap-4 items-start sm:items-center justify-between">
          <div className="flex gap-2">
            {["all", "cours", "td", "tp", "exam"].map((type) => (
              <Button
                key={type}
                variant={filterType === type ? "default" : "outline"}
                size="sm"
                onClick={() => setFilterType(type)}
              >
                {type === "all" ? "All" : formatSessionType(type as any)}
              </Button>
            ))}
          </div>

          <div className="flex gap-2">
            <Button variant="outline" className="gap-2 bg-transparent">
              <Printer className="w-4 h-4" />
              Print
            </Button>
            <Button variant="outline" className="gap-2">
              <Download className="w-4 h-4" />
              Export PDF
            </Button>
          </div>
        </div>

        {loading ? (
          <div className="flex items-center justify-center py-12">
            <Loader2 className="w-8 h-8 animate-spin text-primary" />
          </div>
        ) : (
          <>
            {/* Stats */}
            <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
              {[
                { type: "cours", count: sessions.filter((s) => s.session_type === "cours").length },
                { type: "td", count: sessions.filter((s) => s.session_type === "td").length },
                { type: "tp", count: sessions.filter((s) => s.session_type === "tp").length },
                { type: "exam", count: sessions.filter((s) => s.session_type === "exam").length },
                { type: "event", count: sessions.filter((s) => s.session_type === "event").length },
              ].map(({ type, count }) => (
                <Card key={type} className={filterType === type ? "ring-2 ring-primary" : ""}>
                  <CardContent className="p-4 text-center">
                    <Badge className={`${getSessionTypeBadgeColor(type as any)} mb-2`}>
                      {formatSessionType(type as any)}
                    </Badge>
                    <div className="text-2xl font-bold">{count}</div>
                  </CardContent>
                </Card>
              ))}
            </div>

            {/* Calendar */}
            {calendarSessions.length > 0 ? (
              <ProfessorScheduleCalendar sessions={calendarSessions} />
            ) : (
              <Card>
                <CardContent className="py-12 text-center text-muted-foreground">
                  No scheduled sessions found
                </CardContent>
              </Card>
            )}
          </>
        )}
      </div>
    </div>
  )
}
