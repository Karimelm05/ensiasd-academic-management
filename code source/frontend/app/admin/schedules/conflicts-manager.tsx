"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import {
  AlertTriangle,
  CheckCircle2,
  Zap,
  Clock,
  MapPin,
  User,
  Calendar,
  ChevronRight,
  Sparkles,
  Shield,
  RefreshCw
} from "lucide-react"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import api from "@/lib/axios"
import { toast } from "sonner"

interface Conflict {
  id: number
  conflict_type: string
  severity: string
  description: string
  resolution_status: string
  schedule: {
    id: number
    date: string
    start_time: string
    end_time: string
    session_type: string
    module_name: string
    module_code: string
    professor_name: string
    room_name: string
    room_id: number
  }
  conflicting_schedule: {
    id: number
    date: string
    start_time: string
    end_time: string
    session_type: string
    module_name: string
    module_code: string
    professor_name: string
    room_name: string
    room_id: number
  }
  suggested_resolutions: Array<{
    type: string
    schedule_id?: number
    new_room_id?: number
    new_room_name?: string
    shift_hours?: number
    description: string
  }>
}

interface ConflictsManagerProps {
  generationId: string
  onBack: () => void
  onConflictsResolved: () => void
}

export function ConflictsManager({ generationId, onBack, onConflictsResolved }: ConflictsManagerProps) {
  const [conflicts, setConflicts] = useState<Conflict[]>([])
  const [loading, setLoading] = useState(true)
  const [resolving, setResolving] = useState(false)
  const [selectedConflict, setSelectedConflict] = useState<Conflict | null>(null)
  const [showResolutionDialog, setShowResolutionDialog] = useState(false)

  useEffect(() => {
    loadConflicts()
  }, [])

  const loadConflicts = async () => {
    try {
      setLoading(true)
      const response = await api.get(`/timetable-generation/${generationId}/conflicts`)
      setConflicts(response.data.conflicts || [])
    } catch (error: any) {
      toast.error("Failed to load conflicts")
      console.error(error)
    } finally {
      setLoading(false)
    }
  }

  const handleAutoResolveAll = async () => {
    try {
      setResolving(true)
      const response = await api.post(`/timetable-generation/${generationId}/conflicts/auto-resolve`)
      
      toast.success(
        `✨ ${response.data.resolved} conflicts resolved automatically!`,
        {
          description: `${response.data.failed || 0} failed. Refreshing...`
        }
      )
      
      setTimeout(() => {
        loadConflicts()
        onConflictsResolved()
      }, 1500)
    } catch (error: any) {
      toast.error("Auto-resolution failed", {
        description: error.response?.data?.error || "Please try again"
      })
    } finally {
      setResolving(false)
    }
  }

  const handleResolveConflict = async (conflict: Conflict, strategy: any) => {
    try {
      await api.post(`/timetable-generation/conflicts/${conflict.id}/resolve`, {
        strategy: strategy.type,
        params: {
          new_room_id: strategy.new_room_id,
          shift_hours: strategy.shift_hours
        }
      })
      
      toast.success("Conflict resolved!", {
        description: strategy.description
      })
      
      setShowResolutionDialog(false)
      loadConflicts()
      onConflictsResolved()
    } catch (error: any) {
      toast.error("Resolution failed", {
        description: error.response?.data?.error || "Please try again"
      })
    }
  }

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'destructive'
      case 'high': return 'destructive'
      case 'medium': return 'secondary'
      default: return 'secondary'
    }
  }

  const getConflictIcon = (type: string) => {
    switch (type) {
      case 'professor_double_booking': return User
      case 'classroom_double_booking': return MapPin
      case 'student_group_conflict': return AlertTriangle
      default: return AlertTriangle
    }
  }

  if (loading) {
    return (
      <Card>
        <CardContent className="flex items-center justify-center py-12">
          <RefreshCw className="w-8 h-8 animate-spin text-muted-foreground" />
        </CardContent>
      </Card>
    )
  }

  return (
    <>
      <Card className="border-2">
        <CardHeader className="bg-gradient-to-r from-orange-50 to-red-50 dark:from-orange-950/20 dark:to-red-950/20">
          <div className="flex items-center justify-between">
            <div>
              <CardTitle className="text-2xl flex items-center gap-2">
                <AlertTriangle className="w-6 h-6 text-orange-500" />
                Conflict Resolution Center
              </CardTitle>
              <CardDescription className="mt-2 text-base">
                {conflicts.length === 0 ? (
                  <span className="text-green-600 font-medium flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4" />
                    No conflicts detected • Timetable is optimized
                  </span>
                ) : (
                  <span className="text-orange-600 font-medium">
                    {conflicts.length} conflict{conflicts.length > 1 ? 's' : ''} detected • AI-powered resolution available
                  </span>
                )}
              </CardDescription>
            </div>
            <div className="flex items-center gap-2">
              {conflicts.length > 0 && (
                <Button 
                  onClick={handleAutoResolveAll}
                  disabled={resolving}
                  className="gap-2 bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700"
                >
                  {resolving ? (
                    <>
                      <RefreshCw className="w-4 h-4 animate-spin" />
                      Resolving...
                    </>
                  ) : (
                    <>
                      <Sparkles className="w-4 h-4" />
                      Auto-Resolve All
                    </>
                  )}
                </Button>
              )}
              <Button variant="outline" onClick={onBack} className="gap-2">
                <ChevronRight className="w-4 h-4 rotate-180" />
                Back
              </Button>
            </div>
          </div>
        </CardHeader>

        <CardContent className="p-6">
          {conflicts.length === 0 ? (
            <div className="text-center py-16">
              <div className="relative inline-block">
                <Shield className="w-24 h-24 mx-auto mb-6 text-green-500" />
                <CheckCircle2 className="w-12 h-12 absolute -bottom-2 -right-2 text-green-600 bg-white dark:bg-gray-900 rounded-full" />
              </div>
              <h3 className="text-2xl font-bold mb-3 text-green-600">Perfect! No Conflicts Detected</h3>
              <p className="text-muted-foreground text-lg">
                Your timetable is fully optimized with zero scheduling conflicts.
              </p>
              <p className="text-sm text-muted-foreground mt-2">
                All professors, rooms, and time slots are properly assigned without overlaps.
              </p>
            </div>
          ) : (
            <div className="space-y-6">
              {conflicts.map((conflict) => {
                const Icon = getConflictIcon(conflict.conflict_type)
                return (
                  <Card key={conflict.id} className="border-l-4 border-l-orange-500 shadow-md hover:shadow-lg transition-shadow">
                    <CardHeader className="pb-4">
                      <div className="flex items-start justify-between">
                        <div className="flex items-start gap-3">
                          <div className="p-2 bg-orange-100 dark:bg-orange-900/20 rounded-lg">
                            <Icon className="w-5 h-5 text-orange-600" />
                          </div>
                          <div>
                            <CardTitle className="text-lg flex items-center gap-2">
                              {conflict.conflict_type.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
                              <Badge variant={getSeverityColor(conflict.severity) as any} className="ml-2">
                                {conflict.severity}
                              </Badge>
                            </CardTitle>
                            <CardDescription className="mt-1 text-base">
                              {conflict.description}
                            </CardDescription>
                          </div>
                        </div>
                      </div>
                    </CardHeader>

                    <CardContent className="space-y-4">
                      {/* Conflicting Sessions */}
                      <div className="grid md:grid-cols-2 gap-4">
                        <div className="p-4 bg-red-50 dark:bg-red-950/20 rounded-lg border border-red-200 dark:border-red-800">
                          <p className="text-sm font-semibold text-red-600 dark:text-red-400 mb-2">Session 1</p>
                          <div className="space-y-1 text-sm">
                            <div className="flex items-center gap-2">
                              <Calendar className="w-4 h-4 text-muted-foreground" />
                              <span className="font-medium">{conflict.schedule.module_name}</span>
                              <Badge variant="outline" className="text-xs">{conflict.schedule.session_type}</Badge>
                            </div>
                            <div className="flex items-center gap-2 text-muted-foreground">
                              <Clock className="w-4 h-4" />
                              {conflict.schedule.start_time} - {conflict.schedule.end_time}
                            </div>
                            <div className="flex items-center gap-2 text-muted-foreground">
                              <User className="w-4 h-4" />
                              {conflict.schedule.professor_name}
                            </div>
                            <div className="flex items-center gap-2 text-muted-foreground">
                              <MapPin className="w-4 h-4" />
                              {conflict.schedule.room_name}
                            </div>
                          </div>
                        </div>

                        <div className="p-4 bg-red-50 dark:bg-red-950/20 rounded-lg border border-red-200 dark:border-red-800">
                          <p className="text-sm font-semibold text-red-600 dark:text-red-400 mb-2">Session 2 (Conflicting)</p>
                          <div className="space-y-1 text-sm">
                            <div className="flex items-center gap-2">
                              <Calendar className="w-4 h-4 text-muted-foreground" />
                              <span className="font-medium">{conflict.conflicting_schedule.module_name}</span>
                              <Badge variant="outline" className="text-xs">{conflict.conflicting_schedule.session_type}</Badge>
                            </div>
                            <div className="flex items-center gap-2 text-muted-foreground">
                              <Clock className="w-4 h-4" />
                              {conflict.conflicting_schedule.start_time} - {conflict.conflicting_schedule.end_time}
                            </div>
                            <div className="flex items-center gap-2 text-muted-foreground">
                              <User className="w-4 h-4" />
                              {conflict.conflicting_schedule.professor_name}
                            </div>
                            <div className="flex items-center gap-2 text-muted-foreground">
                              <MapPin className="w-4 h-4" />
                              {conflict.conflicting_schedule.room_name}
                            </div>
                          </div>
                        </div>
                      </div>

                      {/* Resolution Suggestions */}
                      {conflict.suggested_resolutions && conflict.suggested_resolutions.length > 0 && (
                        <div className="p-4 bg-blue-50 dark:bg-blue-950/20 rounded-lg border border-blue-200 dark:border-blue-800">
                          <p className="text-sm font-semibold text-blue-600 dark:text-blue-400 mb-3 flex items-center gap-2">
                            <Sparkles className="w-4 h-4" />
                            AI-Powered Resolution Suggestions
                          </p>
                          <div className="space-y-2">
                            {conflict.suggested_resolutions.slice(0, 3).map((suggestion, idx) => (
                              <Button
                                key={idx}
                                variant="outline"
                                className="w-full justify-start text-left h-auto py-3"
                                onClick={() => handleResolveConflict(conflict, suggestion)}
                              >
                                <div className="flex items-center gap-3 w-full">
                                  <div className="p-1.5 bg-blue-100 dark:bg-blue-900/30 rounded">
                                    <Zap className="w-4 h-4 text-blue-600" />
                                  </div>
                                  <span className="flex-1 text-sm">{suggestion.description}</span>
                                  <ChevronRight className="w-4 h-4" />
                                </div>
                              </Button>
                            ))}
                          </div>
                        </div>
                      )}
                    </CardContent>
                  </Card>
                )
              })}
            </div>
          )}
        </CardContent>
      </Card>
    </>
  )
}
