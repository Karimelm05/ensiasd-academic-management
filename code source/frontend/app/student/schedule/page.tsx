"use client"

import { useState, useEffect } from "react"
import { DashboardHeader } from "@/components/dashboard-header"
import { ScheduleCalendar } from "@/components/schedule-calendar"
import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Download, Printer, Loader2 } from "lucide-react"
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

export default function StudentSchedulePage() {
  const [filters, setFilters] = useState({
    cours: true,
    td: true,
    tp: true,
    exam: true,
    event: true,
  })
  const [sessions, setSessions] = useState<Session[]>([])
  const [loading, setLoading] = useState(true)
  const [majorName, setMajorName] = useState("")

  useEffect(() => {
    const stored = localStorage.getItem("student")
    if (stored) {
      try {
        const parsed = JSON.parse(stored)
        if (parsed.id) {
          fetchSchedules(parsed.id)
        }
      } catch (e) {
        console.error("Error parsing student data", e)
      }
    }
  }, [])

  const fetchSchedules = async (studentId: number) => {
    try {
      setLoading(true)
      const response = await axios.get(`/timetable-generation/schedules/student/${studentId}`)
      
      const apiSessions: ApiSession[] = response.data.schedules || []
      setMajorName(response.data.major_name || "")
      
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

  const filteredSessions = sessions.filter((s) => filters[s.type as keyof typeof filters])

  const toggleFilter = (type: keyof typeof filters) => {
    setFilters((prev) => ({ ...prev, [type]: !prev[type] }))
  }

  return (
    <div className="min-h-screen">
      <DashboardHeader title="My Timetable" subtitle={majorName || "Semester 1"} />

      <div className="p-6 space-y-6">
        {/* Filters & Actions */}
        <div className="flex flex-col sm:flex-row gap-4 items-start sm:items-center justify-between">
          <div className="flex gap-2 flex-wrap">
            {(["cours", "td", "tp", "exam", "event"] as const).map((type) => (
              <Button
                key={type}
                variant={filters[type] ? "default" : "outline"}
                size="sm"
                onClick={() => toggleFilter(type)}
                className={filters[type] ? "" : "opacity-50"}
              >
                {formatSessionType(type)}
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
              Export
            </Button>
          </div>
        </div>

        {/* Legend */}
        <Card>
          <CardContent className="p-4">
            <div className="flex flex-wrap gap-4 items-center">
              <span className="text-sm font-medium">Legend:</span>
              {["cours", "td", "tp", "exam", "event"].map((type) => (
                <Badge key={type} className={getSessionTypeBadgeColor(type as any)}>
                  {formatSessionType(type as any)}
                </Badge>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Calendar */}
        {loading ? (
          <Card>
            <CardContent className="py-12 flex items-center justify-center">
              <Loader2 className="w-8 h-8 animate-spin text-primary" />
            </CardContent>
          </Card>
        ) : (
          <ScheduleCalendar sessions={filteredSessions} showConflicts={false} />
        )}
      </div>
    </div>
  )
}
