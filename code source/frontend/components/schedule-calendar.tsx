"use client"

import { useState, useMemo } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { MapPin, User, Clock, BookOpen, Calendar as CalendarIcon } from "lucide-react"
import { type Session, getSessionTypeColor, formatSessionType, getSessionTypeBadgeColor } from "@/lib/data"
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"

interface ScheduleCalendarProps {
  sessions: Session[]
  onSessionClick?: (session: Session) => void
  editable?: boolean
  showConflicts?: boolean
}

const weekDays = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi"]
// Time slots matching the university timetable structure: 1h45 slots
const timeSlots = [
  { start: "08:30", end: "10:15", label: "8H30" },
  { start: "10:30", end: "12:15", label: "10H30" },
  { start: "14:30", end: "16:15", label: "14H30" },
  { start: "16:30", end: "18:15", label: "16H30" }
]

export function ScheduleCalendar({ sessions, onSessionClick, editable = false, showConflicts = true }: ScheduleCalendarProps) {
  const [selectedSession, setSelectedSession] = useState<Session | null>(null)
  const [filterType, setFilterType] = useState<string>("all")

  // Create recurring weekly template from all sessions
  const weeklyTemplate = useMemo(() => {
    if (!sessions.length) return []
    
    // Group sessions by day of week and create a recurring template
    const template: Record<string, Session[]> = {}
    
    sessions.forEach(session => {
      const date = new Date(session.date)
      const dayOfWeek = date.getDay() === 0 ? 6 : date.getDay() - 1 // 0=Monday, 6=Sunday
      const key = `${dayOfWeek}_${session.startTime}_${session.moduleId}_${session.type}`
      
      if (!template[key]) {
        template[key] = []
      }
      template[key].push(session)
    })
    
    // For each unique slot, keep only one representative session
    // If there are multiple (like TP groups), we'll show both
    const recurringSchedule: Session[] = []
    Object.values(template).forEach(groupedSessions => {
      // Take the first occurrence of each unique session pattern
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

  // Filter sessions by type and validate they have proper time data
  const filteredSessions = useMemo(() => {
    const validSessions = weeklyTemplate.filter(s => {
      // Only include sessions with valid start and end times
      return s.startTime && s.endTime && s.startTime !== '' && s.endTime !== ''
    })
    
    if (filterType === "all") return validSessions
    return validSessions.filter(s => s.type === filterType)
  }, [weeklyTemplate, filterType])

  // Get statistics
  const stats = useMemo(() => {
    const byType = sessions.reduce((acc, s) => {
      acc[s.type] = (acc[s.type] || 0) + 1
      return acc
    }, {} as Record<string, number>)
    
    const professors = new Set(sessions.map(s => s.professorName)).size
    const rooms = new Set(sessions.map(s => s.roomName)).size
    
    return { byType, professors, rooms, total: sessions.length }
  }, [sessions])

  const getSessionsForSlot = (dayIndex: number, timeSlot: typeof timeSlots[0]) => {
    // Get sessions for this day of week and time slot from the recurring template
    return filteredSessions.filter((s) => {
      if (!s.startTime) return false
      
      // Get day of week from the session date
      const sessionDate = new Date(s.date)
      const sessionDayOfWeek = sessionDate.getDay() === 0 ? 6 : sessionDate.getDay() - 1 // 0=Monday
      
      if (sessionDayOfWeek !== dayIndex) return false
      
      // Check if session starts within this time slot
      const sessionStart = s.startTime.substring(0, 5) // HH:MM format
      return sessionStart >= timeSlot.start && sessionStart < timeSlot.end
    })
  }

  // Get all sessions for a specific day (to check for conflicts)
  const getSessionsForDay = (dayIndex: number) => {
    return filteredSessions.filter(s => {
      const sessionDate = new Date(s.date)
      const sessionDayOfWeek = sessionDate.getDay() === 0 ? 6 : sessionDate.getDay() - 1
      return sessionDayOfWeek === dayIndex
    })
  }

  // Check if sessions are actual conflicts (same professor or room at same time)
  const areConflicting = (session1: Session, session2: Session) => {
    // Same professor or same room = conflict
    return (
      (session1.professorName === session2.professorName && !session1.professorName?.includes('TBD')) ||
      (session1.roomName === session2.roomName)
    )
  }

  const handleSessionClick = (session: Session) => {
    setSelectedSession(session)
    if (onSessionClick) onSessionClick(session)
  }
  
  const getWeekSessions = () => {
    return filteredSessions.length
  }

  return (
    <>
      <Card className="border-2">
        <CardHeader className="pb-4 bg-gradient-to-r from-blue-50 to-purple-50 dark:from-blue-950/20 dark:to-purple-950/20">
          <div className="flex items-center justify-between mb-4">
            <div>
              <CardTitle className="text-xl flex items-center gap-2 mb-2">
                <CalendarIcon className="w-5 h-5" />
                Emploi du Temps - Récurrent Hebdomadaire
              </CardTitle>
              <div className="text-sm text-muted-foreground">
                {getWeekSessions()} sessions par semaine (Planning qui se répète)
              </div>
            </div>
          </div>

          {/* Statistics Bar */}
          <div className="grid grid-cols-5 gap-3 mb-4">
            <div className="bg-white dark:bg-gray-900 p-3 rounded-lg border">
              <div className="text-2xl font-bold text-blue-600">{stats.total}</div>
              <div className="text-xs text-muted-foreground">Total Sessions</div>
            </div>
            <div className="bg-white dark:bg-gray-900 p-3 rounded-lg border">
              <div className="text-2xl font-bold text-green-600">{stats.byType.cours || 0}</div>
              <div className="text-xs text-muted-foreground">Cours</div>
            </div>
            <div className="bg-white dark:bg-gray-900 p-3 rounded-lg border">
              <div className="text-2xl font-bold text-orange-600">{stats.byType.td || 0}</div>
              <div className="text-xs text-muted-foreground">TD</div>
            </div>
            <div className="bg-white dark:bg-gray-900 p-3 rounded-lg border">
              <div className="text-2xl font-bold text-purple-600">{stats.byType.tp || 0}</div>
              <div className="text-xs text-muted-foreground">TP</div>
            </div>
            <div className="bg-white dark:bg-gray-900 p-3 rounded-lg border">
              <div className="text-2xl font-bold text-pink-600">{stats.professors}</div>
              <div className="text-xs text-muted-foreground">Professeurs</div>
            </div>
          </div>

          {/* Filter and Legend */}
          <div className="flex items-center justify-between">
            <div className="flex gap-2">
              {[
                { value: "all", label: "Tous", count: stats.total },
                { value: "cours", label: "Cours", count: stats.byType.cours || 0 },
                { value: "td", label: "TD", count: stats.byType.td || 0 },
                { value: "tp", label: "TP", count: stats.byType.tp || 0 }
              ].map((type) => (
                <Button
                  key={type.value}
                  variant={filterType === type.value ? "default" : "outline"}
                  size="sm"
                  onClick={() => setFilterType(type.value)}
                  className={`${filterType === type.value ? "shadow-md" : ""}`}
                >
                  {type.label} ({type.count})
                </Button>
              ))}
            </div>
            <div className="flex gap-2">
              {["cours", "td", "tp"].map((type) => (
                <Badge key={type} variant="outline" className={getSessionTypeBadgeColor(type as any)}>
                  {formatSessionType(type as any)}
                </Badge>
              ))}
            </div>
          </div>
        </CardHeader>

        <CardContent className="p-0">
          <div className="overflow-x-auto">
            <div className="min-w-[900px]">
              {/* Header */}
              <div className="grid grid-cols-[120px_repeat(6,1fr)] border-b bg-gradient-to-r from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800">
                <div className="p-3 text-xs font-semibold text-muted-foreground flex items-center justify-center">
                  <Clock className="w-4 h-4 mr-2" />
                  HORAIRE
                </div>
                {weekDays.map((day, idx) => (
                  <div key={day} className="p-3 text-center border-l">
                    <div className="text-sm font-semibold">{day}</div>
                    <div className="text-xs text-muted-foreground">
                      {/* Recurring schedule - no specific dates */}
                    </div>
                  </div>
                ))}
              </div>

              {/* Time slots */}
              {timeSlots.map((timeSlot, timeIdx) => (
                <div key={timeSlot.label} className="grid grid-cols-[120px_repeat(6,1fr)] border-b min-h-[120px] hover:bg-gray-50/50 dark:hover:bg-gray-900/20 transition-colors">
                  <div className="p-3 text-sm font-semibold text-muted-foreground border-r bg-gradient-to-r from-gray-50/50 to-transparent dark:from-gray-900/50 flex flex-col items-start justify-center">
                    <div className="text-base">{timeSlot.label}</div>
                    <div className="text-xs opacity-70">{timeSlot.end}</div>
                  </div>
                  {weekDays.map((_, dayIndex) => {
                    const slotSessions = getSessionsForSlot(dayIndex, timeSlot)
                    const allDaySessions = getSessionsForDay(dayIndex)
                    
                    return (
                      <div key={dayIndex} className="border-l relative p-2">{slotSessions.length > 0 && (
                          <div className="flex flex-col gap-1 h-full">
                            {slotSessions.map((session, sessionIdx) => {
                              if (!session.startTime || !session.endTime) return null
                              
                              const needsProfessor = session.professorName?.includes('TBD') || session.professorName?.includes('affecter')
                              
                              // Check for conflicts with other sessions (only if showConflicts is true)
                              const hasConflict = showConflicts && allDaySessions.some(other => {
                                if (other.id === session.id) return false
                                const [otherStartHour, otherStartMin] = other.startTime.split(':').map(Number)
                                const [otherEndHour, otherEndMin] = other.endTime?.split(':').map(Number) || [otherStartHour + 2, 0]
                                
                                const [startHour, startMin] = session.startTime.split(':').map(Number)
                                const [endHour, endMin] = session.endTime.split(':').map(Number)
                                
                                const sessionStart = startHour * 60 + startMin
                                const sessionEnd = endHour * 60 + endMin
                                const otherStart = otherStartHour * 60 + otherStartMin
                                const otherEnd = otherEndHour * 60 + otherEndMin
                                
                                // Check time overlap AND conflict (same prof/room)
                                return sessionStart < otherEnd && sessionEnd > otherStart && areConflicting(session, other)
                              })
                              
                              // Check if this is a TP group session (for displaying group info)
                              const isTPGroup = session.type === 'tp' && session.groupName && session.groupName !== 'All'
                              
                              return (
                                <button
                                  key={session.id}
                                  onClick={() => handleSessionClick(session)}
                                  className={`w-full p-3 rounded-lg text-left text-xs transition-all duration-200 hover:scale-[1.02] hover:shadow-xl hover:z-50 ${getSessionTypeColor(session.type)} ${
                                    hasConflict ? "ring-2 ring-red-500 ring-offset-1 animate-pulse" : ""
                                  } ${
                                    needsProfessor ? "opacity-80 border-2 border-dashed border-yellow-300" : "shadow-md"
                                  }`}
                                >
                                  <div className="space-y-1.5">
                                    <div className="flex items-start justify-between gap-2">
                                      <div className="font-bold text-white leading-tight flex-1">
                                        {session.moduleName}
                                      </div>
                                      <Badge variant="secondary" className="text-[9px] px-1.5 py-0.5 h-4 bg-white/30 shrink-0">
                                        {formatSessionType(session.type)}
                                      </Badge>
                                    </div>
                                    
                                    {isTPGroup && (
                                      <div className="bg-white/20 text-white text-[9px] px-2 py-1 rounded font-semibold">
                                        {session.groupName}
                                      </div>
                                    )}
                                    
                                    {showConflicts && hasConflict && (
                                      <div className="bg-red-500/90 text-white text-[9px] px-2 py-1 rounded font-bold">
                                        ⚠️ CONFLIT
                                      </div>
                                    )}
                                    
                                    <div className="flex items-center gap-1.5 opacity-95 text-white/90">
                                      <User className={`w-3 h-3 flex-shrink-0 ${needsProfessor ? 'animate-pulse' : ''}`} />
                                      <span className={`truncate ${needsProfessor ? 'italic font-semibold' : ''}`}>
                                        {needsProfessor ? '⚠️ ' : ''}{session.professorName}
                                      </span>
                                    </div>
                                    
                                    <div className="flex items-center gap-1.5 opacity-90 text-white/85">
                                      <MapPin className="w-3 h-3 flex-shrink-0" />
                                      <span className="truncate">{session.roomName}</span>
                                    </div>
                                  </div>
                                </button>
                              )
                            })}
                          </div>
                        )}
                      </div>
                    )
                  })}
                </div>
              ))}
            </div>
          </div>
          
          {filteredSessions.length === 0 && (
            <div className="text-center py-12 text-muted-foreground bg-gray-50/50 dark:bg-gray-900/20">
              <BookOpen className="w-12 h-12 mx-auto mb-4 opacity-30" />
              <p className="font-medium">Aucune session à afficher</p>
              <p className="text-sm mt-1">Essayez de changer le filtre ou la semaine</p>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Session Detail Modal */}
      <Dialog open={!!selectedSession} onOpenChange={() => setSelectedSession(null)}>
        <DialogContent className="sm:max-w-[500px]">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2 text-lg">
              <Badge className={getSessionTypeBadgeColor(selectedSession?.type || "cours")}>
                {formatSessionType(selectedSession?.type || "cours")}
              </Badge>
              <span className="flex-1">{selectedSession?.moduleName}</span>
            </DialogTitle>
          </DialogHeader>

          {selectedSession && (
            <div className="space-y-4">
              {selectedSession.status === "conflict" && (
                <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm flex items-start gap-2">
                  <span className="text-lg">⚠️</span>
                  <div>
                    <div className="font-semibold">Conflit détecté</div>
                    <div className="text-xs mt-1">{selectedSession.conflictReason}</div>
                  </div>
                </div>
              )}
              
              {(selectedSession.professorName?.includes('TBD') || selectedSession.professorName?.includes('affecter')) && (
                <div className="p-3 bg-yellow-50 border border-yellow-200 rounded-lg text-yellow-800 text-sm flex items-start gap-2">
                  <span className="text-lg">⚡</span>
                  <div>
                    <div className="font-semibold">Professeur non affecté</div>
                    <div className="text-xs mt-1">Cette session nécessite l'affectation d'un professeur</div>
                  </div>
                </div>
              )}

              <div className="grid grid-cols-1 gap-3">
                <div className={`flex items-start gap-3 p-3 rounded-lg border ${
                  (selectedSession.professorName?.includes('TBD') || selectedSession.professorName?.includes('affecter'))
                    ? 'bg-yellow-50 dark:bg-yellow-950/20 border-yellow-200 dark:border-yellow-800'
                    : 'bg-blue-50 dark:bg-blue-950/20 border-blue-200 dark:border-blue-800'
                }`}>
                  <User className={`w-5 h-5 mt-0.5 flex-shrink-0 ${
                    (selectedSession.professorName?.includes('TBD') || selectedSession.professorName?.includes('affecter'))
                      ? 'text-yellow-600'
                      : 'text-blue-600'
                  }`} />
                  <div className="flex-1">
                    <div className="text-xs text-muted-foreground">Professeur</div>
                    <div className="font-medium">{selectedSession.professorName}</div>
                  </div>
                </div>
                
                <div className="flex items-start gap-3 p-3 bg-purple-50 dark:bg-purple-950/20 rounded-lg border border-purple-200 dark:border-purple-800">
                  <MapPin className="w-5 h-5 text-purple-600 mt-0.5 flex-shrink-0" />
                  <div className="flex-1">
                    <div className="text-xs text-muted-foreground">Salle</div>
                    <div className="font-medium">{selectedSession.roomName}</div>
                  </div>
                </div>
                
                <div className="flex items-start gap-3 p-3 bg-green-50 dark:bg-green-950/20 rounded-lg border border-green-200 dark:border-green-800">
                  <Clock className="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" />
                  <div className="flex-1">
                    <div className="text-xs text-muted-foreground">Horaire</div>
                    <div className="font-medium">
                      {selectedSession.startTime} - {selectedSession.endTime}
                    </div>
                    <div className="text-xs text-muted-foreground mt-1">
                      {new Date(selectedSession.date).toLocaleDateString("fr-FR", { 
                        weekday: 'long', 
                        day: 'numeric', 
                        month: 'long', 
                        year: 'numeric' 
                      })}
                    </div>
                  </div>
                </div>
                
                <div className="flex items-start gap-3 p-3 bg-orange-50 dark:bg-orange-950/20 rounded-lg border border-orange-200 dark:border-orange-800">
                  <BookOpen className="w-5 h-5 text-orange-600 mt-0.5 flex-shrink-0" />
                  <div className="flex-1">
                    <div className="text-xs text-muted-foreground">Groupe</div>
                    <div className="font-medium">{selectedSession.groupName}</div>
                  </div>
                </div>
              </div>

              {editable && (
                <div className="flex gap-2 pt-4 border-t">
                  <Button variant="outline" className="flex-1">
                    Modifier
                  </Button>
                  <Button variant="destructive" className="flex-1">
                    Supprimer
                  </Button>
                </div>
              )}
            </div>
          )}
        </DialogContent>
      </Dialog>
    </>
  )
}
