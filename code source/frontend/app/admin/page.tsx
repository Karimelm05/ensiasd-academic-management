 "use client"

import { useEffect, useState } from "react"
import { DashboardHeader } from "@/components/dashboard-header"
import { StatCard } from "@/components/stat-card"
import { ScheduleCalendar } from "@/components/schedule-calendar"
import { NotificationList } from "@/components/notification-list"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { 
  Users, 
  Calendar, 
  BookOpen, 
  AlertTriangle, 
  Plus, 
  Sparkles, 
  Building2, 
  ArrowUpRight,
  CheckCircle2,
  XCircle,
  Clock,
  AlertCircle,
  ChevronRight,
  UserPlus,
  RefreshCcw
} from "lucide-react"
import { WorkloadChart } from "@/components/workload-chart"
import {
  mockUsers,
  mockSessions,
  mockNotifications,
  mockModules,
  mockRooms,
  getSessionTypeBadgeColor,
  formatSessionType,
} from "@/lib/data"
import Link from "next/link"
import { cn } from "@/lib/utils"
import { fetchAdminDashboard, fetchProfessorsWorkload, type AdminDashboardResponse, type ProfessorWorkloadItem } from "@/lib/api"

export default function AdminDashboard() {
  const [dashboard, setDashboard] = useState<AdminDashboardResponse | null>(null)
  const [workload, setWorkload] = useState<ProfessorWorkloadItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false

    async function load() {
      try {
        const [dashboardData, workloadData] = await Promise.all([
          fetchAdminDashboard().catch((err) => {
            console.error("Failed to fetch dashboard:", err)
            return null
          }),
          fetchProfessorsWorkload().catch((err) => {
            console.error("Failed to fetch workload:", err)
            return []
          }),
        ])
        if (!cancelled) {
          setDashboard(dashboardData)
          setWorkload(workloadData || [])
          console.log("Dashboard data loaded:", dashboardData)
        }
      } catch (err: any) {
        if (!cancelled) {
          console.error("Error loading dashboard:", err)
          setError(err?.message || "Could not load the dashboard")
        }
      } finally {
        if (!cancelled) {
          setLoading(false)
        }
      }
    }

    load()

    return () => {
      cancelled = true
    }
  }, [])

  // Use real data from dashboard or fallback to mock data
  const conflicts = dashboard?.conflicts || []
  const recentSchedules = dashboard?.recent_schedules || []
  const upcomingEvents = dashboard?.upcoming_events || []
  const notifications = dashboard?.notifications || []

  // Convert recent schedules to update format
  const recentUpdates = recentSchedules.slice(0, 4).map((schedule, index) => {
    const sessionTypeLabel = schedule.session_type === 'cours' ? 'Lecture' : schedule.session_type === 'td' ? 'Tutorial' : 'Lab'
    return {
      id: schedule.id,
      icon: Calendar,
      iconBg: schedule.session_type === 'cours' ? "bg-blue-100" : schedule.session_type === 'td' ? "bg-purple-100" : "bg-amber-100",
      iconColor: schedule.session_type === 'cours' ? "text-blue-600" : schedule.session_type === 'td' ? "text-purple-600" : "text-amber-600",
      title: `${sessionTypeLabel}: ${schedule.module_name || 'Module'} - ${schedule.room_name || 'Room TBA'}`,
      subtitle: `${schedule.professor_name || 'TBA'} • ${schedule.date}`,
      time: schedule.start_time || 'TBA'
    }
  })

  // System alerts based on real data
  const systemAlerts = [
    ...(conflicts.length > 0 ? [{
      id: 1,
      type: "error" as const,
      title: "Schedule Conflicts Detected",
      description: `${conflicts.length} conflict${conflicts.length > 1 ? 's' : ''} need${conflicts.length === 1 ? 's' : ''} resolution.`,
    }] : []),
    ...(upcomingEvents.length > 0 ? [{
      id: 2,
      type: "info" as const,
      title: "Upcoming Events",
      description: `${upcomingEvents.length} event${upcomingEvents.length > 1 ? 's' : ''} scheduled for the next 7 days.`,
    }] : []),
    ...(dashboard?.current_academic_session ? [{
      id: 3,
      type: "info" as const,
      title: "Active Academic Session",
      description: `${dashboard.current_academic_session.name} (${dashboard.current_academic_session.academic_year})`,
    }] : []),
  ]

  const getAlertIcon = (type: string) => {
    switch (type) {
      case "error": return <AlertCircle className="w-4 h-4 text-red-600" />
      case "warning": return <AlertTriangle className="w-4 h-4 text-amber-600" />
      case "info": return <AlertCircle className="w-4 h-4 text-blue-600" />
      default: return <AlertCircle className="w-4 h-4" />
    }
  }

  const getAlertBg = (type: string) => {
    switch (type) {
      case "error": return "bg-red-50"
      case "warning": return "bg-amber-50"
      default: return "bg-card"
    }
  }

  return (
    <div className="min-h-screen bg-background">
      <DashboardHeader
        title="Admin Dashboard"
        subtitle={`Welcome back! Here's an overview of the university's schedule management.`}
        notificationCount={0}
      />

      {loading && (
        <div className="flex items-center justify-center p-12">
          <RefreshCcw className="w-8 h-8 animate-spin text-primary" />
          <span className="ml-3 text-muted-foreground">Loading dashboard...</span>
        </div>
      )}

      {error && (
        <div className="p-6">
          <Card className="border-red-200 bg-red-50">
            <CardContent className="p-6">
              <div className="flex items-center gap-3 text-red-600">
                <AlertTriangle className="w-5 h-5" />
                <p className="font-medium">Error: {error}</p>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {!loading && !error && (
      <div className="mx-auto w-full max-w-[1600px] p-4 lg:p-6 space-y-6 animate-fade-in">
        {/* Stats Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard
            title="Total Professors"
            value={loading ? "..." : dashboard?.statistics.total_professors ?? 0}
            subtitle="Total number of professors"
            icon={Users}
            variant="primary"
          />
          <StatCard 
            title="Total Students" 
            value={loading ? "..." : dashboard?.statistics.total_students ?? 0} 
            subtitle="Total number of students" 
            icon={Users} 
            variant="success"
          />
          <StatCard
            title="Total Classrooms"
            value={loading ? "..." : dashboard?.statistics.total_classrooms ?? 0}
            subtitle="Registered rooms"
            icon={Building2}
            variant="default"
          />
          <StatCard
            title="Unresolved Conflicts"
            value={loading ? "..." : dashboard?.unresolved_conflicts ?? 0}
            subtitle="Scheduling conflicts"
            icon={AlertTriangle}
            variant={(dashboard?.unresolved_conflicts ?? 0) > 0 ? "warning" : "success"}
          />
        </div>

        {/* Main Content Grid */}
        <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
          {/* Recent Updates */}
          <div className="xl:col-span-2">
            <Card>
              <CardHeader className="pb-3">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-base font-semibold">Recent Timetable Updates</CardTitle>
                  <Link href="/admin/logs">
                    <Button variant="ghost" size="sm" className="text-primary hover:text-primary/80 gap-1">
                      View All <ChevronRight className="w-4 h-4" />
                    </Button>
                  </Link>
                </div>
              </CardHeader>
              <CardContent className="space-y-1">
                {recentUpdates.length === 0 && (
                  <div className="py-6 text-center text-sm text-muted-foreground">
                    <p>No timetable updates yet.</p>
                    <Link href="/admin/schedules" className="mt-1 inline-block font-medium text-primary hover:underline">
                      Go to timetables
                    </Link>
                  </div>
                )}
                {recentUpdates.map((update) => (
                  <div 
                    key={update.id} 
                    className="flex items-center gap-4 p-3 rounded-xl hover:bg-muted/50 transition-colors cursor-pointer group"
                  >
                    <div className={cn("w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0", update.iconBg)}>
                      <update.icon className={cn("w-5 h-5", update.iconColor)} />
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="font-medium text-sm group-hover:text-primary transition-colors">{update.title}</p>
                      <p className="text-xs text-muted-foreground mt-0.5">{update.subtitle}</p>
                    </div>
                    <span className="text-xs text-muted-foreground flex-shrink-0">{update.time}</span>
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>

          {/* System Alerts */}
          <div>
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-base font-semibold">System Alerts</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {systemAlerts.map((alert) => (
                  <div 
                    key={alert.id} 
                    className={cn(
                      "p-3 rounded-lg border",
                      getAlertBg(alert.type),
                      alert.type === "error" ? "border-red-200" : alert.type === "warning" ? "border-amber-200" : "border-border"
                    )}
                  >
                    <div className="flex items-start gap-3">
                      <div className="mt-0.5">{getAlertIcon(alert.type)}</div>
                      <div>
                        <p className="font-medium text-sm">{alert.title}</p>
                        <p className="text-xs text-muted-foreground mt-0.5">{alert.description}</p>
                      </div>
                    </div>
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>
        </div>

        {/* Alerts Section */}
        {!loading && conflicts.length > 0 && (
          <div className="grid grid-cols-1 gap-4">
            <Card className="border-red-200">
              <CardHeader className="pb-3">
                <CardTitle className="text-base flex items-center gap-2 text-red-700">
                  <AlertTriangle className="size-4" strokeWidth={1.5} aria-hidden="true" />
                  Conflicts Detected
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-2">
                {conflicts.slice(0, 5).map((conflict) => (
                  <div key={conflict.id} className="flex items-center justify-between gap-3 p-3 rounded-lg border">
                    <div>
                      <p className="font-medium text-sm">{conflict.module_name}</p>
                      <p className="text-xs text-muted-foreground">{conflict.conflict_reason}</p>
                      <p className="text-xs text-muted-foreground mt-1">
                        Type: <span className="font-medium">{conflict.conflict_type}</span>
                      </p>
                    </div>
                    <Link href={`/admin/schedules?highlight=${conflict.schedule_id}`}>
                      <Button size="sm" variant="outline" className="bg-white hover:bg-red-50 hover:text-red-600 hover:border-red-200">
                        View
                      </Button>
                    </Link>
                  </div>
                ))}
                {conflicts.length > 5 && (
                  <div className="text-center pt-2">
                    <Link href="/admin/schedules">
                      <Button variant="ghost" size="sm" className="text-red-600 hover:text-red-700">
                        View all {conflicts.length} conflicts
                      </Button>
                    </Link>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
        )}

        {/* Calendar and Charts */}
        <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
          <div className="xl:col-span-2">
            <Card>
              <CardHeader>
                <CardTitle className="text-base font-semibold">Schedule Overview</CardTitle>
              </CardHeader>
              <CardContent>
                {loading ? (
                  <div className="flex items-center justify-center py-12">
                    <RefreshCcw className="w-6 h-6 animate-spin text-muted-foreground" />
                  </div>
                ) : recentSchedules.length > 0 ? (
                  <div className="space-y-2">
                    {recentSchedules.slice(0, 10).map((schedule) => (
                      <div key={schedule.id} className="p-3 rounded-lg border bg-card hover:bg-muted/50 transition-colors">
                        <div className="flex items-center justify-between">
                          <div className="flex-1">
                            <div className="flex items-center gap-2 mb-1">
                              <Badge variant="outline" className={
                                schedule.session_type === 'cours' ? 'border-blue-500 text-blue-600' :
                                schedule.session_type === 'td' ? 'border-purple-500 text-purple-600' :
                                'border-amber-500 text-amber-600'
                              }>
                                {formatSessionType(schedule.session_type as any)}
                              </Badge>
                              <span className="font-medium text-sm">{schedule.module_name}</span>
                            </div>
                            <div className="text-xs text-muted-foreground">
                              {schedule.professor_name} • {schedule.room_name} • {schedule.date} {schedule.start_time}
                            </div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="py-8 text-center text-sm text-muted-foreground">
                    <p>No scheduled sessions for the next 7 days.</p>
                    <Link href="/admin/schedules" className="mt-1 inline-block font-medium text-primary hover:underline">
                      Generate a timetable
                    </Link>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
          <div className="space-y-6">
            <WorkloadChart professors={workload} compact />
            <NotificationList notifications={notifications.map(n => ({
              id: n.id.toString(),
              title: n.title || 'Notification',
              message: n.message || '',
              timestamp: n.created_at || '',
              read: n.is_read,
              type: (n.type || 'info') as 'info' | 'warning' | 'error' | 'success'
            }))} compact />
          </div>
        </div>
      </div>
      )}
    </div>
  )
}
