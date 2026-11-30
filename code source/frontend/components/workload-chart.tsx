"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Badge } from "@/components/ui/badge"
import { AlertTriangle } from "lucide-react"
import { getProfessorTypeBadge, getProfessorTypeLabel } from "@/lib/data"
import type { ProfessorWorkloadItem } from "@/lib/api"

interface WorkloadChartProps {
  professors: ProfessorWorkloadItem[]
  compact?: boolean
}

export function WorkloadChart({ professors, compact = false }: WorkloadChartProps) {
  const profList = professors

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-base">Teacher Workload</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {profList.length === 0 ? (
          <div className="text-center py-8 text-muted-foreground">
            <p className="text-sm">No workload data available</p>
            <p className="text-xs mt-1">Make sure professors have a type assigned and course assignments</p>
          </div>
        ) : (
          profList.slice(0, compact ? 4 : undefined).map((prof) => {
            const percentage = ((prof.current_hours || 0) / (prof.max_hours || 1)) * 100
            const isOverload = prof.is_overloaded || percentage >= 100
            const isNearLimit = !isOverload && percentage >= 80

            return (
              <div key={prof.id} className="space-y-2">
                <div className="flex items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-sm font-medium">{prof.name}</span>
                    <Badge variant="outline" className={getProfessorTypeBadge(prof.professor_type as any)}>
                      {getProfessorTypeLabel(prof.professor_type as any)}
                    </Badge>
                  </div>
                  <span
                    className={`shrink-0 text-sm font-medium tabular-nums ${isOverload ? "text-red-600" : isNearLimit ? "text-amber-600" : "text-muted-foreground"}`}
                  >
                    {prof.current_hours}h / {prof.max_hours}h
                  </span>
                </div>
                <Progress
                  aria-label={prof.name}
                  value={Math.min(percentage, 100)}
                  className={`h-2 ${isOverload ? "[&>div]:bg-red-500" : isNearLimit ? "[&>div]:bg-amber-500" : ""}`}
                />
                {isOverload && (
                  <p className="flex items-center gap-1.5 text-xs text-red-700">
                    <AlertTriangle className="size-3.5 shrink-0" strokeWidth={1.5} aria-hidden="true" />
                    Exceeds maximum hours quota
                  </p>
                )}
              </div>
            )
          })
        )}
      </CardContent>
    </Card>
  )
}
