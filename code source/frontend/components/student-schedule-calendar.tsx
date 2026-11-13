"use client"

import { useState, useMemo } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { MapPin, User, Clock, BookOpen } from "lucide-react"
import { type Session, getSessionTypeColor, formatSessionType, getSessionTypeBadgeColor } from "@/lib/data"
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog"

interface StudentScheduleCalendarProps {
  sessions: Session[]
}

const weekDays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
const timeSlots = [
  { start: "08:30", end: "10:15", label: "8:30 AM" },
  { start: "10:30", end: "12:15", label: "10:30 AM" },
  { start: "14:30", end: "16:15", label: "2:30 PM" },
  { start: "16:30", end: "18:15", label: "4:30 PM" }
]

export function StudentScheduleCalendar({ sessions }: StudentScheduleCalendarProps) {
  const [selectedSession, setSelectedSession] = useState<Session | null>(null)

  // Create recurring weekly template from all sessions
  const weeklyTemplate = useMemo(() => {
    if (!sessions.length) return []
    
    const template: Record<string, Session[]> = {}
    
    sessions.forEach(session => {
      const date = new Date(session.date)
      const dayOfWeek = date.getDay() === 0 ? 6 : date.getDay() - 1
      const key = `${dayOfWeek}_${session.startTime}_${session.moduleId}_${session.type}`
      
      if (!template[key]) {
        template[key] = []
      }
      template[key].push(session)
    })
    
    const recurringSchedule: Session[] = []
    Object.values(template).forEach(groupedSessions => {
      const uniqueGroups: Record<string, Session> = {}
      groupedSessions.forEach(s => {
        const groupKey = s.groupName || 'all'
        if (!uniqueGroups[groupKey]) {
          uniqueGroups[groupKey] = s
        }
      })
      recurringSchedule.push(...Object.values(uniqueGroups))
    })
    
    return recurringSchedule
  }, [sessions])

  const filteredSessions = useMemo(() => {
    return weeklyTemplate.filter(s => {
      return s.startTime && s.endTime && s.startTime !== '' && s.endTime !== ''
    })
  }, [weeklyTemplate])

  const getSessionsForSlot = (dayIndex: number, timeSlot: typeof timeSlots[0]) => {
    return filteredSessions.filter((s) => {
      if (!s.startTime) return false
      
      const sessionDate = new Date(s.date)
      const sessionDayOfWeek = sessionDate.getDay() === 0 ? 6 : sessionDate.getDay() - 1
      
      if (sessionDayOfWeek !== dayIndex) return false
      
      const sessionStart = s.startTime.substring(0, 5)
      return sessionStart >= timeSlot.start && sessionStart < timeSlot.end
    })
  }

  const handleSessionClick = (session: Session) => {
    setSelectedSession(session)
  }

  return (
    <>
      <Card className="border-2">
        <CardHeader className="pb-4 bg-gradient-to-r from-blue-50 to-purple-50 dark:from-blue-950/20 dark:to-purple-950/20">
          <CardTitle className="text-xl font-bold">Weekly Schedule</CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          <div className="overflow-x-auto">
            <div className="min-w-[800px]">
              {/* Header */}
              <div className="grid grid-cols-[100px_repeat(6,1fr)] border-b">
                <div className="p-3 bg-muted/50 font-semibold text-sm">Time</div>
                {weekDays.map((day) => (
                  <div
                    key={day}
                    className="p-3 bg-muted/50 text-center font-semibold text-sm border-l"
                  >
                    {day}
                  </div>
                ))}
              </div>

              {/* Time slots */}
              {timeSlots.map((slot) => (
                <div key={slot.start} className="grid grid-cols-[100px_repeat(6,1fr)] border-b min-h-[120px]">
                  <div className="p-3 bg-muted/30 text-sm font-medium flex flex-col justify-center">
                    <div>{slot.label}</div>
                    <div className="text-xs text-muted-foreground mt-1">
                      {slot.start}-{slot.end}
                    </div>
                  </div>
                  
                  {weekDays.map((_, dayIndex) => {
                    const sessionsInSlot = getSessionsForSlot(dayIndex, slot)
                    
                    return (
                      <div
                        key={dayIndex}
                        className="p-2 border-l relative hover:bg-muted/20 transition-colors"
                      >
                        {sessionsInSlot.length > 0 ? (
                          <div className="space-y-2">
                            {sessionsInSlot.map((session) => (
                              <button
                                key={session.id}
                                onClick={() => handleSessionClick(session)}
                                className={`w-full text-left p-2 rounded-lg border-l-4 transition-all hover:shadow-md ${getSessionTypeColor(
                                  session.type
                                )}`}
                              >
                                <div className="flex items-start justify-between gap-1 mb-1">
                                  <span className="font-semibold text-xs leading-tight line-clamp-2">
                                    {session.moduleName}
                                  </span>
                                  <Badge
                                    className={`${getSessionTypeBadgeColor(session.type)} text-[10px] px-1 py-0 h-4 shrink-0`}
                                  >
                                    {formatSessionType(session.type)}
                                  </Badge>
                                </div>
                                <div className="space-y-0.5 text-[10px] text-muted-foreground">
                                  <div className="flex items-center gap-1">
                                    <User className="w-3 h-3 shrink-0" />
                                    <span className="truncate">{session.professorName}</span>
                                  </div>
                                  <div className="flex items-center gap-1">
                                    <MapPin className="w-3 h-3 shrink-0" />
                                    <span className="truncate">{session.roomName}</span>
                                  </div>
                                </div>
                              </button>
                            ))}
                          </div>
                        ) : (
                          <div className="h-full flex items-center justify-center text-muted-foreground/30 text-xs">
                            -
                          </div>
                        )}
                      </div>
                    )
                  })}
                </div>
              ))}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Session Details Dialog */}
      <Dialog open={!!selectedSession} onOpenChange={() => setSelectedSession(null)}>
        <DialogContent className="sm:max-w-[500px]">
          <DialogHeader>
            <DialogTitle className="text-xl">{selectedSession?.moduleName}</DialogTitle>
          </DialogHeader>
          {selectedSession && (
            <div className="space-y-4">
              <div className="flex items-center gap-2">
                <Badge className={getSessionTypeBadgeColor(selectedSession.type)}>
                  {formatSessionType(selectedSession.type)}
                </Badge>
                <Badge variant="outline">{selectedSession.groupName}</Badge>
              </div>

              <div className="space-y-3">
                <div className="flex items-start gap-3 p-3 bg-muted/50 rounded-lg">
                  <BookOpen className="w-5 h-5 mt-0.5 text-primary" />
                  <div className="flex-1">
                    <div className="text-sm font-medium text-muted-foreground">Module</div>
                    <div className="font-semibold">{selectedSession.moduleName}</div>
                  </div>
                </div>

                <div className="flex items-start gap-3 p-3 bg-muted/50 rounded-lg">
                  <User className="w-5 h-5 mt-0.5 text-primary" />
                  <div className="flex-1">
                    <div className="text-sm font-medium text-muted-foreground">Professor</div>
                    <div className="font-semibold">{selectedSession.professorName}</div>
                  </div>
                </div>

                <div className="flex items-start gap-3 p-3 bg-muted/50 rounded-lg">
                  <Clock className="w-5 h-5 mt-0.5 text-primary" />
                  <div className="flex-1">
                    <div className="text-sm font-medium text-muted-foreground">Time</div>
                    <div className="font-semibold">
                      {selectedSession.startTime} - {selectedSession.endTime}
                    </div>
                  </div>
                </div>

                <div className="flex items-start gap-3 p-3 bg-muted/50 rounded-lg">
                  <MapPin className="w-5 h-5 mt-0.5 text-primary" />
                  <div className="flex-1">
                    <div className="text-sm font-medium text-muted-foreground">Location</div>
                    <div className="font-semibold">{selectedSession.roomName}</div>
                  </div>
                </div>
              </div>
            </div>
          )}
        </DialogContent>
      </Dialog>
    </>
  )
}
