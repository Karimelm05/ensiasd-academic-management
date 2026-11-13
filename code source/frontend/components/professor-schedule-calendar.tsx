"use client"

import { useState, useMemo } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { MapPin, Clock, BookOpen, ChevronLeft, ChevronRight } from "lucide-react"
import { type Session, getSessionTypeColor, formatSessionType, getSessionTypeBadgeColor } from "@/lib/data"
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog"

interface ProfessorScheduleCalendarProps {
  sessions: Session[]
}

const weekDays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
const timeSlots = [
  { start: "08:30", end: "10:15", label: "8:30 AM" },
  { start: "10:30", end: "12:15", label: "10:30 AM" },
  { start: "14:30", end: "16:15", label: "2:30 PM" },
  { start: "16:30", end: "18:15", label: "4:30 PM" }
]

export function ProfessorScheduleCalendar({ sessions }: ProfessorScheduleCalendarProps) {
  const [selectedSession, setSelectedSession] = useState<Session | null>(null)
  
  // Find the first week with sessions and start there
  const initialWeekOffset = useMemo(() => {
    if (!sessions.length) return 0
    
    const now = new Date()
    const currentDay = now.getDay()
    const diff = currentDay === 0 ? -6 : 1 - currentDay
    const currentMonday = new Date(now)
    currentMonday.setDate(now.getDate() + diff)
    currentMonday.setHours(0, 0, 0, 0)
    
    // Get first session date
    const firstSessionDate = new Date(sessions[0].date)
    const firstSessionMonday = new Date(firstSessionDate)
    const firstSessionDay = firstSessionDate.getDay()
    const firstDiff = firstSessionDay === 0 ? -6 : 1 - firstSessionDay
    firstSessionMonday.setDate(firstSessionDate.getDate() + firstDiff)
    firstSessionMonday.setHours(0, 0, 0, 0)
    
    // Calculate week difference
    const weeksDiff = Math.floor((firstSessionMonday.getTime() - currentMonday.getTime()) / (7 * 24 * 60 * 60 * 1000))
    return weeksDiff
  }, [sessions])
  
  const [currentWeekOffset, setCurrentWeekOffset] = useState(initialWeekOffset)

  // Get sessions for the selected week
  const weekSessions = useMemo(() => {
    if (!sessions.length) return []
    
    // Calculate the start of the week (Monday) based on offset
    const now = new Date()
    const currentDay = now.getDay()
    const diff = currentDay === 0 ? -6 : 1 - currentDay
    const monday = new Date(now)
    monday.setDate(now.getDate() + diff + (currentWeekOffset * 7))
    monday.setHours(0, 0, 0, 0)
    
    const sunday = new Date(monday)
    sunday.setDate(monday.getDate() + 6)
    sunday.setHours(23, 59, 59, 999)
    
    console.log('Week range:', monday.toISOString(), 'to', sunday.toISOString())
    console.log('Total sessions:', sessions.length)
    console.log('Sample session dates:', sessions.slice(0, 3).map(s => s.date))
    
    // Filter sessions for this week only
    const filtered = sessions.filter(session => {
      const sessionDate = new Date(session.date)
      const inRange = sessionDate >= monday && sessionDate <= sunday
      return inRange
    })
    
    console.log('Filtered sessions for this week:', filtered.length)
    return filtered
  }, [sessions, currentWeekOffset])

  // Get week date range for display
  const weekRange = useMemo(() => {
    const now = new Date()
    const currentDay = now.getDay()
    const diff = currentDay === 0 ? -6 : 1 - currentDay
    const monday = new Date(now)
    monday.setDate(now.getDate() + diff + (currentWeekOffset * 7))
    
    const sunday = new Date(monday)
    sunday.setDate(monday.getDate() + 6)
    
    return {
      start: monday.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
      end: sunday.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
    }
  }, [currentWeekOffset])

  const getSessionsForSlot = (dayIndex: number, timeSlot: typeof timeSlots[0]) => {
    return weekSessions.filter((s) => {
      if (!s.startTime) return false
      
      // Get day of week from the session date
      const sessionDate = new Date(s.date)
      const sessionDayOfWeek = sessionDate.getDay() === 0 ? 6 : sessionDate.getDay() - 1
      
      if (sessionDayOfWeek !== dayIndex) return false
      
      // Check if session starts within this time slot
      const sessionStart = s.startTime.substring(0, 5)
      return sessionStart >= timeSlot.start && sessionStart < timeSlot.end
    })
  }

  const handleSessionClick = (session: Session) => {
    setSelectedSession(session)
  }

  const goToPreviousWeek = () => {
    setCurrentWeekOffset(prev => prev - 1)
  }

  const goToNextWeek = () => {
    setCurrentWeekOffset(prev => prev + 1)
  }

  const goToCurrentWeek = () => {
    setCurrentWeekOffset(0)
  }

  return (
    <>
      <Card className="border-2">
        <CardHeader className="pb-4 bg-gradient-to-r from-blue-50 to-purple-50 dark:from-blue-950/20 dark:to-purple-950/20">
          <div className="flex items-center justify-between">
            <CardTitle className="text-xl font-bold">Weekly Schedule</CardTitle>
            <div className="flex items-center gap-2">
              <Button variant="outline" size="sm" onClick={goToPreviousWeek}>
                <ChevronLeft className="w-4 h-4" />
              </Button>
              <Button 
                variant={currentWeekOffset === 0 ? "default" : "outline"} 
                size="sm" 
                onClick={goToCurrentWeek}
              >
                Current Week
              </Button>
              <Button variant="outline" size="sm" onClick={goToNextWeek}>
                <ChevronRight className="w-4 h-4" />
              </Button>
            </div>
          </div>
          <p className="text-sm text-muted-foreground mt-2">
            {weekRange.start} - {weekRange.end}
          </p>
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
                                className={`w-full text-left p-2 rounded-lg  transition-all hover:shadow-md ${getSessionTypeColor(
                                  session.type
                                )}`}
                              >
                                <div className="flex items-start justify-between gap-1 mb-1">
                                  <span className="font-semibold text-white text-xs leading-tight line-clamp-2">
                                    {session.moduleName}
                                  </span>
                                  <Badge
                                    className={`${getSessionTypeBadgeColor(session.type)} text-[10px] px-1 py-0 h-4 shrink-0`}
                                  >
                                    {formatSessionType(session.type)}
                                  </Badge>
                                </div>
                                <div className="space-y-0.5 text-[10px] text-white">
                                  <div className="flex items-center gap-1">
                                    <MapPin className="w-3 h-3 shrink-0" />
                                    <span className="truncate">{session.roomName}</span>
                                  </div>
                                  <div className="flex items-center gap-1">
                                    <Clock className="w-3 h-3 shrink-0" />
                                    <span>
                                      {session.startTime} - {session.endTime}
                                    </span>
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
                    {selectedSession.moduleId && (
                      <div className="text-sm text-muted-foreground">
                        Code: {selectedSession.moduleId}
                      </div>
                    )}
                  </div>
                </div>

                <div className="flex items-start gap-3 p-3 bg-muted/50 rounded-lg">
                  <Clock className="w-5 h-5 mt-0.5 text-primary" />
                  <div className="flex-1">
                    <div className="text-sm font-medium text-muted-foreground">Date & Time</div>
                    <div className="font-semibold">
                      {new Date(selectedSession.date).toLocaleDateString('en-US', {
                        weekday: 'long',
                        year: 'numeric',
                        month: 'long',
                        day: 'numeric'
                      })}
                    </div>
                    <div className="text-sm text-muted-foreground">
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
