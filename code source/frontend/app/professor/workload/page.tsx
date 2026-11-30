"use client"

import { DashboardHeader } from "@/components/dashboard-header"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { Clock, AlertTriangle, CheckCircle } from "lucide-react"

import { fetchProfessorStats, ProfessorStats } from "@/lib/api"
import { useEffect, useState } from "react"
import { toast } from "sonner"

export default function ProfessorWorkloadPage() {
  const [stats, setStats] = useState<ProfessorStats | null>(null)

  useEffect(() => {
    const loadStats = async () => {
      try {
        const professorStr = localStorage.getItem("professor")
        if (professorStr) {
          const professor = JSON.parse(professorStr)
          if (professor.id) {
            const data = await fetchProfessorStats(professor.id)
            setStats(data)
          }
        }
      } catch (error) {
        console.error("Failed to load stats", error)
        toast.error("Error loading workload information")
      }
    }
    loadStats()
  }, [])

  const currentHours = stats ? stats.total : 0
  const maxHours = stats ? stats.target : 20
  const percentage = maxHours > 0 ? (currentHours / maxHours) * 100 : 0

  // Mock weekly breakdown for now as backend doesn't support history yet
  const weeklyBreakdown = [
    { week: "Week 1", hours: 0, max: 20 },
    { week: "Week 2", hours: 0, max: 20 },
    { week: "Week 3", hours: 0, max: 20 },
    { week: "Week 4", hours: currentHours, max: 20 },
  ]

  return (
    <div className="min-h-screen">
      <DashboardHeader title="My Workload" subtitle="Detailed tracking of your teaching hours" />

      <div className="p-6 space-y-6">
        {/* Current Status */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle>Current Status</CardTitle>
                <CardDescription>Current Week</CardDescription>
              </div>
              <Badge variant="outline" className="bg-emerald-50 text-emerald-700 border-emerald-200">
                Standard Load (20h max)
              </Badge>
            </div>
          </CardHeader>
          <CardContent>
            <div className="space-y-6">
              <div className="flex items-center justify-between">
                <div className="space-y-1">
                  <p className="text-4xl font-bold">{currentHours}h</p>
                  <p className="text-muted-foreground">out of {maxHours}h maximum</p>
                </div>
                <div
                  className={`p-4 rounded-full ${percentage >= 100 ? "bg-red-100" : percentage >= 80 ? "bg-amber-100" : "bg-emerald-100"}`}
                >
                  {percentage >= 100 ? (
                    <AlertTriangle className="w-8 h-8 text-red-600" />
                  ) : percentage >= 80 ? (
                    <Clock className="w-8 h-8 text-amber-600" />
                  ) : (
                    <CheckCircle className="w-8 h-8 text-emerald-600" />
                  )}
                </div>
              </div>

              <Progress
                value={Math.min(percentage, 100)}
                className={`h-3 ${percentage >= 100 ? "[&>div]:bg-red-500" : percentage >= 80 ? "[&>div]:bg-amber-500" : ""}`}
              />

              <div className="grid grid-cols-3 gap-4">
                <div className="p-4 rounded-lg bg-blue-50 text-center">
                  <p className="text-2xl font-bold text-blue-700">{stats?.cours || 0}h</p>
                  <p className="text-sm text-blue-600">Lectures</p>
                </div>
                <div className="p-4 rounded-lg bg-violet-50 text-center">
                  <p className="text-2xl font-bold text-violet-700">{stats?.td || 0}h</p>
                  <p className="text-sm text-violet-600">Tutorials</p>
                </div>
                <div className="p-4 rounded-lg bg-emerald-50 text-center">
                  <p className="text-2xl font-bold text-emerald-700">{stats?.tp || 0}h</p>
                  <p className="text-sm text-emerald-600">Labs</p>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Weekly History */}
        <Card>
          <CardHeader>
            <CardTitle>Monthly History</CardTitle>
            <CardDescription>Evolution of your workload</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {weeklyBreakdown.map((week, idx) => {
                const pct = (week.hours / week.max) * 100
                return (
                  <div key={idx} className="space-y-2">
                    <div className="flex items-center justify-between text-sm">
                      <span className="font-medium">{week.week}</span>
                      <span className={pct >= 100 ? "text-red-600 font-medium" : "text-muted-foreground"}>
                        {week.hours}h / {week.max}h
                      </span>
                    </div>
                    <Progress
                      value={Math.min(pct, 100)}
                      className={`h-2 ${pct >= 100 ? "[&>div]:bg-red-500" : pct >= 80 ? "[&>div]:bg-amber-500" : ""}`}
                    />
                  </div>
                )
              })}
            </div>
          </CardContent>
        </Card>

        {/* Equivalences Info */}
        <Card>
          <CardHeader>
            <CardTitle>Equivalence Rules</CardTitle>
            <CardDescription>How your hours are calculated</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="p-4 rounded-lg border">
                <h4 className="font-medium mb-2">Lecture</h4>
                <p className="text-sm text-muted-foreground">1h lecture = 1h counted</p>
              </div>
              <div className="p-4 rounded-lg border">
                <h4 className="font-medium mb-2">Tutorials (TD)</h4>
                <p className="text-sm text-muted-foreground">1h TD = 1.5h counted</p>
              </div>
              <div className="p-4 rounded-lg border">
                <h4 className="font-medium mb-2">Labs (TP)</h4>
                <p className="text-sm text-muted-foreground">1h TP = 1h counted</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
