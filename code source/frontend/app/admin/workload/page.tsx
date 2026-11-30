"use client"

import { useState, useEffect } from "react"
import { DashboardHeader } from "@/components/dashboard-header"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Badge } from "@/components/ui/badge"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { AlertTriangle, CheckCircle, Clock, DollarSign, TrendingUp, Loader2 } from "lucide-react"
import { fetchProfessorsWorkload, ProfessorWorkloadItem } from "@/lib/api"

export default function WorkloadPage() {
  const [filter, setFilter] = useState<"all" | "overload" | "nearlimit">("all")
  const [mounted, setMounted] = useState(false)
  const [professors, setProfessors] = useState<ProfessorWorkloadItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  // Fetch professors workload from API
  useEffect(() => {
    async function loadWorkload() {
      try {
        setLoading(true)
        setError(null)
        const data = await fetchProfessorsWorkload()
        setProfessors(data)
      } catch (err: any) {
        setError(err.message || "Failed to load workload data")
        console.error("Error fetching workload:", err)
      } finally {
        setLoading(false)
      }
    }
    
    loadWorkload()
  }, [])

  // Fix hydration issue by only rendering Tabs after mount
  useEffect(() => {
    setMounted(true)
  }, [])

  const overloadedProfs = professors.filter((p) => p.is_overloaded)
  const nearLimitProfs = professors.filter((p) => {
    const percent = p.utilization_percentage
    return percent >= 80 && percent < 100
  })

  // Filter professors based on selected tab
  const filteredProfessors = filter === "all" 
    ? professors 
    : filter === "overload" 
    ? overloadedProfs 
    : nearLimitProfs

  const totalHours = professors.reduce((acc, p) => acc + p.current_hours, 0)

  // Helper function to get professor type badge styling
  const getProfessorTypeBadge = (type: string) => {
    const typeLower = type.toLowerCase()
    if (typeLower.includes("permanent") || typeLower.includes("professeur")) {
      return "border-blue-500 text-blue-600"
    }
    if (typeLower.includes("assistant") || typeLower.includes("maître")) {
      return "border-purple-500 text-purple-600"
    }
    if (typeLower.includes("vacataire")) {
      return "border-orange-500 text-orange-600"
    }
    return "border-gray-500 text-gray-600"
  }

  return (
    <div className="min-h-screen">
      <DashboardHeader title="Workload" subtitle="Track professor hours and constraints" />

      <div className="p-6 space-y-6">
        {/* Loading State */}
        {loading && (
          <div className="flex items-center justify-center p-12">
            <Loader2 className="w-8 h-8 animate-spin text-primary" />
            <span className="ml-2 text-muted-foreground">Loading data...</span>
          </div>
        )}

        {/* Error State */}
        {error && (
          <Card className="border-red-200 bg-red-50">
            <CardContent className="p-6">
              <div className="flex items-center gap-3 text-red-600">
                <AlertTriangle className="w-5 h-5" />
                <p className="font-medium">Error: {error}</p>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Content - Only show when not loading */}
        {!loading && !error && (
          <>
        {/* Stats Overview */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Card>
            <CardContent className="p-5">
              <div className="flex items-center gap-4">
                <div className="p-3 rounded-xl bg-primary/10 text-primary">
                  <Clock className="w-5 h-5" />
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Total hours</p>
                  <p className="text-2xl font-bold">{totalHours.toFixed(1)}h</p>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-5">
              <div className="flex items-center gap-4">
                <div className="p-3 rounded-xl bg-emerald-500/10 text-emerald-600">
                  <CheckCircle className="w-5 h-5" />
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Professors</p>
                  <p className="text-2xl font-bold">{professors.length}</p>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-5">
              <div className="flex items-center gap-4">
                <div className="p-3 rounded-xl bg-red-500/10 text-red-600">
                  <AlertTriangle className="w-5 h-5" />
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Overloaded</p>
                  <p className="text-2xl font-bold">{overloadedProfs.length}</p>
                  <p className="text-xs text-muted-foreground">professors</p>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-5">
              <div className="flex items-center gap-4">
                <div className="p-3 rounded-xl bg-amber-500/10 text-amber-600">
                  <TrendingUp className="w-5 h-5" />
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Near limit</p>
                  <p className="text-2xl font-bold">{nearLimitProfs.length}</p>
                  <p className="text-xs text-muted-foreground">professors</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Constraints Info */}
        <Card>
          <CardHeader>
            <CardTitle>Rules and weights</CardTitle>
            <CardDescription>Constraints applied to the hour calculation</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="p-4 rounded-lg bg-muted/50">
                <h4 className="font-medium mb-2">Quotas by type</h4>
                <ul className="text-sm text-muted-foreground space-y-1">
                  <li>
                    • Permanent: <strong>20h</strong> max/week
                  </li>
                  <li>
                    • Assistant: <strong>10h</strong> max/week
                  </li>
                  <li>
                    • Adjunct: <strong>Variable</strong>
                  </li>
                </ul>
              </div>
              <div className="p-4 rounded-lg bg-muted/50">
                <h4 className="font-medium mb-2">Weights</h4>
                <ul className="text-sm text-muted-foreground space-y-1">
                  <li>
                    • 1h tutorial = <strong>1.5h</strong> lecture
                  </li>
                  <li>
                    • 10h lab = <strong>10h</strong> lecture
                  </li>
                  <li>
                    • Exam = <strong>2h</strong> flat
                  </li>
                </ul>
              </div>
              <div className="p-4 rounded-lg bg-muted/50">
                <h4 className="font-medium mb-2">Hourly Costs</h4>
                <ul className="text-sm text-muted-foreground space-y-1">
                  <li>
                    • Permanent: <strong>45 DA</strong>/h
                  </li>
                  <li>
                    • Assistant: <strong>35 DA</strong>/h
                  </li>
                  <li>
                    • Adjunct: <strong>25 DA</strong>/h
                  </li>
                </ul>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Professors Workload Table */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle>By professor</CardTitle>
              {mounted && (
                <Tabs value={filter} onValueChange={(value) => setFilter(value as "all" | "overload" | "nearlimit")}>
                  <TabsList>
                    <TabsTrigger value="all">All</TabsTrigger>
                    <TabsTrigger value="overload">Overloaded</TabsTrigger>
                    <TabsTrigger value="nearlimit">Near limit</TabsTrigger>
                  </TabsList>
                </Tabs>
              )}
              {!mounted && (
                <div className="bg-muted inline-flex h-9 w-fit items-center justify-center rounded-lg p-[3px] gap-1">
                  <div className="h-8 w-20 bg-muted-foreground/20 rounded-md animate-pulse" />
                  <div className="h-8 w-24 bg-muted-foreground/20 rounded-md animate-pulse" />
                  <div className="h-8 w-28 bg-muted-foreground/20 rounded-md animate-pulse" />
                </div>
              )}
            </div>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Professor</TableHead>
                  <TableHead>Type</TableHead>
                  <TableHead>Hours</TableHead>
                  <TableHead>Quota used</TableHead>
                  <TableHead>Max</TableHead>
                  <TableHead>Status</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredProfessors.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={7} className="text-center py-8 text-muted-foreground">
                      No teachers found
                    </TableCell>
                  </TableRow>
                ) : (
                  filteredProfessors.map((prof) => {
                    const percentage = prof.utilization_percentage
                    const isOverload = prof.is_overloaded
                    const isNearLimit = percentage >= 80 && percentage < 100

                    return (
                      <TableRow key={prof.id}>
                        <TableCell className="font-medium">
                          <div>
                            <div>{prof.name}</div>
                            {prof.email && (
                              <div className="text-xs text-muted-foreground">{prof.email}</div>
                            )}
                          </div>
                        </TableCell>
                        <TableCell>
                          <Badge variant="outline" className={getProfessorTypeBadge(prof.professor_type)}>
                            {prof.professor_type}
                          </Badge>
                        </TableCell>
                        <TableCell className="font-medium">{prof.current_hours.toFixed(1)}h</TableCell>
                        <TableCell>
                          <div className="flex items-center gap-2">
                            <Progress
                              value={Math.min(percentage, 100)}
                              className={`w-20 h-2 ${isOverload ? "[&>div]:bg-red-500" : isNearLimit ? "[&>div]:bg-amber-500" : ""}`}
                            />
                            <span className="text-sm font-medium">{percentage.toFixed(0)}%</span>
                          </div>
                        </TableCell>
                        <TableCell className="text-muted-foreground">{prof.max_hours}h</TableCell>
                        <TableCell>
                          {isOverload ? (
                            <Badge variant="destructive" className="gap-1">
                              <AlertTriangle className="w-3 h-3" />
                              Overloaded
                            </Badge>
                          ) : isNearLimit ? (
                            <Badge variant="outline" className="border-amber-500 text-amber-600 gap-1">
                              <Clock className="w-3 h-3" />
                              Near
                            </Badge>
                          ) : (
                            <Badge variant="outline" className="border-emerald-500 text-emerald-600 gap-1">
                              <CheckCircle className="w-3 h-3" />
                              OK
                            </Badge>
                          )}
                        </TableCell>
                      </TableRow>
                    )
                  })
                )}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
        </>
        )}
      </div>
    </div>
  )
}
