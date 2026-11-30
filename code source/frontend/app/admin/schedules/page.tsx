"use client"

import { useState, useEffect } from "react"
import axios from "@/lib/axios"
import { DashboardHeader } from "@/components/dashboard-header"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger, DialogFooter, DialogDescription } from "@/components/ui/dialog"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { Separator } from "@/components/ui/separator"
import { ScrollArea } from "@/components/ui/scroll-area"
import { 
  Search, 
  Sparkles, 
  Eye, 
  Calendar, 
  Clock, 
  AlertTriangle, 
  CheckCircle2, 
  XCircle, 
  Loader2, 
  Play, 
  RefreshCw,
  Filter,
  Download,
  TrendingUp,
  Zap,
  Target,
  Activity,
  Info,
  ChevronRight,
  Brain,
  Settings,
  BarChart3,
  Users,
  BookOpen,
  MapPin,
  Trash2
} from "lucide-react"
import { toast } from "@/hooks/use-toast"
import { ScheduleCalendar } from "@/components/schedule-calendar"
import { ConflictsManager } from "./conflicts-manager"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"

interface ConflictInfo {
  id: number
  type: string
  severity: string
  description: string
  affected_sessions: number
  suggested_solution: string
  can_auto_resolve: boolean
}

interface GenerationStats {
  total: number
  completed: number
  inProgress: number
  failed: number
  totalConflicts: number
  avgSuccessRate: number
  avgGenerationTime: number
}

export default function TimetablePage() {
  const [generations, setGenerations] = useState<any[]>([])
  const [sessions, setSessions] = useState<any[]>([])
  const [conflicts, setConflicts] = useState<ConflictInfo[]>([])
  const [academicSessions, setAcademicSessions] = useState<any[]>([])
  const [majors, setMajors] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [searchQuery, setSearchQuery] = useState("")
  const [statusFilter, setStatusFilter] = useState("all")
  const [isGenerateDialogOpen, setIsGenerateDialogOpen] = useState(false)
  const [selectedGeneration, setSelectedGeneration] = useState<any>(null)
  const [generatingStatus, setGeneratingStatus] = useState<string | null>(null)
  const [generationProgress, setGenerationProgress] = useState(0)
  const [currentGenerationStep, setCurrentGenerationStep] = useState("")
  const [activeTab, setActiveTab] = useState("generations")
  const [stats, setStats] = useState<GenerationStats>({
    total: 0,
    completed: 0,
    inProgress: 0,
    failed: 0,
    totalConflicts: 0,
    avgSuccessRate: 0,
    avgGenerationTime: 0
  })
  const [formData, setFormData] = useState({
    academic_session_id: "",
    major_id: "",
    generation_mode: "full_generation",
    algorithm_choice: "or_tools",
    priority_mode: "balance_workload"
  })

  useEffect(() => {
    fetchGenerations()
    fetchAcademicSessions()
    fetchMajors()
  }, [])

  useEffect(() => {
    calculateStats()
  }, [generations])

  const calculateStats = () => {
    const total = generations.length
    const completed = generations.filter(g => g.status === "completed").length
    const inProgress = generations.filter(g => g.status === "processing" || g.status === "queued").length
    const failed = generations.filter(g => g.status === "failed").length
    const totalConflicts = generations.reduce((acc, g) => acc + (g.unresolved_conflicts || 0), 0)
    
    const completedGens = generations.filter(g => g.status === "completed")
    const avgSuccessRate = completedGens.length > 0 
      ? completedGens.reduce((acc, g) => acc + (g.success_rate || 0), 0) / completedGens.length 
      : 0
    const avgGenerationTime = completedGens.length > 0
      ? completedGens.reduce((acc, g) => acc + (g.generation_time_seconds || 0), 0) / completedGens.length
      : 0

    setStats({
      total,
      completed,
      inProgress,
      failed,
      totalConflicts,
      avgSuccessRate,
      avgGenerationTime
    })
  }

  const fetchGenerations = async () => {
    try {
      const response = await axios.get("/timetable-generation/requests")
      setGenerations(response.data)
    } catch (error) {
      toast({ title: "Error", description: "Failed to fetch generations", variant: "destructive" })
    } finally {
      setLoading(false)
    }
  }

  const fetchAcademicSessions = async () => {
    try {
      const response = await axios.get("/academic-sessions")
      setAcademicSessions(response.data)
      
      if (response.data.length > 0) {
        setFormData(prev => ({ ...prev, academic_session_id: response.data[0].id.toString() }))
      }
    } catch (error) {
      console.error("Failed to fetch academic sessions", error)
    }
  }

  const fetchMajors = async () => {
    try {
      const response = await axios.get("/majors")
      setMajors(response.data)
    } catch (error) {
      console.error("Failed to fetch majors", error)
    }
  }

  const fetchSchedules = async (generationId: string) => {
    try {
      const response = await axios.get(`/timetable-generation/${generationId}/schedules`)
      setSessions(Array.isArray(response.data) ? response.data : [])
      console.log(response.data);
      
    } catch (error) {
      console.error("Failed to fetch schedules:", error)
      toast({ title: "Error", description: "Failed to fetch schedules", variant: "destructive" })
    }
  }

  const fetchConflicts = async (generationId: string) => {
    try {
      const response = await axios.get(`/timetable-generation/${generationId}/conflicts`)
      const apiConflicts = Array.isArray(response.data) ? response.data : []
      
      // Transform backend conflicts to frontend format
      const transformedConflicts: ConflictInfo[] = apiConflicts.map((conflict: any) => ({
        id: conflict.id,
        type: conflict.conflict_type || "UNKNOWN",
        severity: conflict.severity || "medium",
        description: conflict.description || "No description available",
        affected_sessions: 2, // Could be calculated based on schedule_id and conflicting_schedule_id
        suggested_solution: conflict.resolution_status === 'auto_resolved' 
          ? "Automatically resolved" 
          : "Manual resolution required",
        can_auto_resolve: conflict.resolution_status === 'pending'
      }))
      
      setConflicts(transformedConflicts)
    } catch (error) {
      console.error("Failed to fetch conflicts:", error)
      setConflicts([])
    }
  }

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!formData.major_id) {
      toast({ 
        title: "Validation Error", 
        description: "Please select a major for the timetable generation", 
        variant: "destructive" 
      })
      return
    }

    setGeneratingStatus("queued")
    setGenerationProgress(10)
    setCurrentGenerationStep("Initializing generation request...")
    
    try {
      const response = await axios.post("/timetable-generation/requests", formData)
      toast({ 
        title: "🚀 Generation Started!", 
        description: "AI is now crafting your optimal timetable..." 
      })
      setGeneratingStatus("processing")
      setGenerationProgress(25)
      setCurrentGenerationStep("Collecting data and validating constraints...")
      handleCloseDialog()
      
      // Enhanced polling with progress simulation
      let progressValue = 25
      const progressInterval = setInterval(() => {
        if (progressValue < 85) {
          progressValue += Math.random() * 5
          setGenerationProgress(Math.min(progressValue, 85))
          
          // Update step messages
          if (progressValue < 40) {
            setCurrentGenerationStep("Analyzing course requirements and constraints...")
          } else if (progressValue < 60) {
            setCurrentGenerationStep("Building optimization model...")
          } else if (progressValue < 80) {
            setCurrentGenerationStep("Solving constraints and optimizing schedule...")
          } else {
            setCurrentGenerationStep("Finalizing and validating results...")
          }
        }
      }, 800)

      const interval = setInterval(async () => {
        try {
          const genResponse = await axios.get(`/timetable-generation/requests/${response.data.request_id}`)
          
          if (genResponse.data.status === "completed") {
            setGeneratingStatus(null)
            setGenerationProgress(100)
            setCurrentGenerationStep("Completed!")
            clearInterval(interval)
            clearInterval(progressInterval)
            fetchGenerations()
            
            toast({ 
              title: "✨ Success!", 
              description: `Generated ${genResponse.data.total_schedules_created} schedules with ${genResponse.data.success_rate?.toFixed(1)}% success rate`,
            })
            
            // Reset after delay
            setTimeout(() => {
              setGenerationProgress(0)
              setCurrentGenerationStep("")
            }, 3000)
          } else if (genResponse.data.status === "failed") {
            setGeneratingStatus(null)
            setGenerationProgress(0)
            setCurrentGenerationStep("")
            clearInterval(interval)
            clearInterval(progressInterval)
            
            toast({ 
              title: "❌ Generation Failed", 
              description: genResponse.data.error_message || "Unable to complete generation", 
              variant: "destructive" 
            })
          }
        } catch (pollError) {
          clearInterval(interval)
          clearInterval(progressInterval)
          setGeneratingStatus(null)
          setGenerationProgress(0)
        }
      }, 2000)

      setTimeout(() => {
        clearInterval(interval)
        clearInterval(progressInterval)
        if (generatingStatus) {
          setGeneratingStatus(null)
          setGenerationProgress(0)
          setCurrentGenerationStep("")
        }
      }, 120000) // Stop after 2 minutes
    } catch (error: any) {
      setGeneratingStatus(null)
      setGenerationProgress(0)
      setCurrentGenerationStep("")
      toast({ 
        title: "Error", 
        description: error.response?.data?.error || "Generation failed to start", 
        variant: "destructive" 
      })
    }
  }

  const handleViewSchedules = async (generation: any) => {
    setSelectedGeneration(generation)
    setActiveTab("schedules")
    await fetchSchedules(generation.generation_id)
    await fetchConflicts(generation.generation_id)
  }

  const handleViewCalendar = async (generation: any) => {
    setSelectedGeneration(generation)
    setActiveTab("calendar")
    await fetchSchedules(generation.generation_id)
  }

  const handleBackToGenerations = () => {
    setSelectedGeneration(null)
    setSessions([])
    setConflicts([])
    setActiveTab("generations")
  }

  const handlePublish = async (generationId: string) => {
    if (!confirm("Publish this timetable to all users? This action cannot be undone.")) return
    
    try {
      await axios.post(`/timetable-generation/${generationId}/publish`)
      toast({ 
        title: "📢 Published!", 
        description: "Timetable is now visible to all students and professors" 
      })
      fetchGenerations()
    } catch (error: any) {
      toast({ 
        title: "Error", 
        description: error.response?.data?.error || "Publish failed", 
        variant: "destructive" 
      })
    }
  }

  const handleResolveConflict = async (conflictId: number) => {
    // Mock conflict resolution
    toast({ 
      title: "🔧 Resolving Conflict", 
      description: "Applying AI-suggested solution..." 
    })
    
    setTimeout(() => {
      setConflicts(prev => prev.filter(c => c.id !== conflictId))
      toast({ 
        title: "✅ Conflict Resolved", 
        description: "Schedule has been adjusted successfully" 
      })
    }, 1500)
  }

  const handleDeleteGeneration = async (generationId: string) => {
    if (!confirm("Delete this generation? This action cannot be undone.")) return
    
    try {
      await axios.delete(`/timetable-generation/${generationId}`)
      toast({ title: "Deleted", description: "Generation removed successfully" })
      fetchGenerations()
    } catch (error: any) {
      toast({ 
        title: "Error", 
        description: error.response?.data?.error || "Delete failed", 
        variant: "destructive" 
      })
    }
  }

  const handleCloseDialog = () => {
    setIsGenerateDialogOpen(false)
    setFormData({
      academic_session_id: academicSessions[0]?.id?.toString() || "",
      major_id: "",
      generation_mode: "full_generation",
      algorithm_choice: "or_tools",
      priority_mode: "balance_workload"
    })
  }

  const getStatusBadge = (status: string) => {
    const configs: any = {
      completed: { 
        className: "bg-gradient-to-r from-green-500 to-emerald-500 text-white border-0", 
        icon: <CheckCircle2 className="w-3 h-3 mr-1" /> 
      },
      failed: { 
        className: "bg-gradient-to-r from-red-500 to-rose-500 text-white border-0", 
        icon: <XCircle className="w-3 h-3 mr-1" /> 
      },
      processing: { 
        className: "bg-gradient-to-r from-blue-500 to-cyan-500 text-white border-0", 
        icon: <Loader2 className="w-3 h-3 mr-1 animate-spin" /> 
      },
      queued: { 
        className: "bg-gradient-to-r from-yellow-500 to-amber-500 text-white border-0", 
        icon: <Clock className="w-3 h-3 mr-1" /> 
      },
      cancelled: { 
        className: "bg-gray-400 text-white border-0", 
        icon: <XCircle className="w-3 h-3 mr-1" /> 
      }
    }
    const config = configs[status] || configs.queued
    return (
      <Badge className={config.className}>
        {config.icon}
        {status}
      </Badge>
    )
  }

  const getSeverityBadge = (severity: string) => {
    const colors: any = {
      high: "bg-red-100 text-red-800 border-red-200",
      medium: "bg-yellow-100 text-yellow-800 border-yellow-200",
      low: "bg-blue-100 text-blue-800 border-blue-200"
    }
    return <Badge variant="outline" className={colors[severity]}>{severity}</Badge>
  }

  const filteredGenerations = generations.filter(g => {
      const matchesSearch = (g.academic_session_name || "").toLowerCase().includes(searchQuery.toLowerCase()) ||
                          (g.generation_id || "").toLowerCase().includes(searchQuery.toLowerCase())
      const matchesStatus = statusFilter === "all" || g.status === statusFilter
      return matchesSearch && matchesStatus
    })

  const getMajorName = (majorData: any) => {
    try {
      // Handle new format: array of major names
      if (Array.isArray(majorData)) {
        if (majorData.length === 0) return "Unknown"
        if (majorData[0] === "All Majors") return "All Majors"
        return majorData.join(", ")
      }
      
      // Handle old format: JSON string of IDs
      if (typeof majorData === 'string') {
        const majorIds = JSON.parse(majorData)
        if (Array.isArray(majorIds) && majorIds.length > 0) {
          const major = majors.find(m => m.id === majorIds[0])
          return major?.name || "Unknown"
        }
        return "All Majors"
      }
      
      return "Unknown"
    } catch {
      return "Unknown"
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-background via-background to-muted/20">
      <DashboardHeader 
        title="AI Timetable Generator" 
        subtitle="Intelligent scheduling powered by advanced optimization algorithms" 
      />

      <div className="p-4 lg:p-6 space-y-6 animate-fade-in">
        

        {/* Enhanced Stats Dashboard */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <Card className="border-0 shadow-lg bg-gradient-to-br from-purple-500 to-indigo-600 text-white overflow-hidden card-hover">
            <CardContent className="p-6">
              <div className="flex items-start justify-between">
                <div>
                  <div className="text-3xl font-bold mb-1">{stats.total}</div>
                  <div className="text-sm text-purple-100">Total Generations</div>
                  <div className="text-xs text-purple-200 mt-2">All time</div>
                </div>
                <div className="p-3 rounded-xl bg-white/20 backdrop-blur-sm">
                  <Sparkles className="w-6 h-6" />
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="border-0 shadow-lg bg-gradient-to-br from-green-500 to-emerald-600 text-white overflow-hidden card-hover">
            <CardContent className="p-6">
              <div className="flex items-start justify-between">
                <div>
                  <div className="text-3xl font-bold mb-1">{stats.completed}</div>
                  <div className="text-sm text-green-100">Completed</div>
                  <div className="text-xs text-green-200 mt-2 flex items-center gap-1">
                    <TrendingUp className="w-3 h-3" />
                    {stats.avgSuccessRate.toFixed(1)}% avg success
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-white/20 backdrop-blur-sm">
                  <CheckCircle2 className="w-6 h-6" />
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="border-0 shadow-lg bg-gradient-to-br from-blue-500 to-cyan-600 text-white overflow-hidden card-hover">
            <CardContent className="p-6">
              <div className="flex items-start justify-between">
                <div>
                  <div className="text-3xl font-bold mb-1">{stats.inProgress}</div>
                  <div className="text-sm text-blue-100">In Progress</div>
                  <div className="text-xs text-blue-200 mt-2 flex items-center gap-1">
                    {stats.inProgress > 0 ? (
                      <>
                        <Activity className="w-3 h-3 animate-pulse" />
                        Active now
                      </>
                    ) : (
                      'No active generations'
                    )}
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-white/20 backdrop-blur-sm">
                  {stats.inProgress > 0 ? (
                    <Loader2 className="w-6 h-6 animate-spin" />
                  ) : (
                    <Activity className="w-6 h-6" />
                  )}
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="border-0 shadow-lg bg-gradient-to-br from-orange-500 to-red-600 text-white overflow-hidden card-hover">
            <CardContent className="p-6">
              <div className="flex items-start justify-between">
                <div>
                  <div className="text-3xl font-bold mb-1">{stats.totalConflicts}</div>
                  <div className="text-sm text-orange-100">Total Conflicts</div>
                  <div className="text-xs text-orange-200 mt-2">Detected issues</div>
                </div>
                <div className="p-3 rounded-xl bg-white/20 backdrop-blur-sm">
                  <AlertTriangle className="w-6 h-6" />
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Generation Progress Bar */}
        {generatingStatus && (
          <Card className="border-2 border-primary shadow-xl bg-gradient-to-r from-primary/5 to-primary/10">
            <CardContent className="p-6">
              <div className="flex items-center gap-4 mb-4">
                <div className="p-3 rounded-xl bg-primary/10">
                  <Brain className="w-6 h-6 text-primary animate-pulse" />
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold text-lg">AI Generation in Progress</h3>
                  <p className="text-sm text-muted-foreground">{currentGenerationStep}</p>
                </div>
                <Badge className="bg-primary text-primary-foreground">
                  {generationProgress.toFixed(0)}%
                </Badge>
              </div>
              <Progress value={generationProgress} className="h-3" />
            </CardContent>
          </Card>
        )}

        {/* Main Content Tabs */}
        <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-4">
          <div className="flex items-center justify-between">
            <TabsList className="bg-muted/50">
              <TabsTrigger value="generations" className="gap-2">
                <BarChart3 className="w-4 h-4" />
                Generation History
              </TabsTrigger>
              <TabsTrigger value="schedules" className="gap-2" disabled={!selectedGeneration}>
                <BookOpen className="w-4 h-4" />
                Generated Schedules
              </TabsTrigger>
              <TabsTrigger value="calendar" className="gap-2" disabled={!selectedGeneration}>
                <Calendar className="w-4 h-4" />
                Calendar View
              </TabsTrigger>
              <TabsTrigger value="conflicts" className="gap-2" disabled={!selectedGeneration}>
                <AlertTriangle className="w-4 h-4" />
                Conflicts {conflicts.length > 0 && `(${conflicts.length})`}
              </TabsTrigger>
            </TabsList>
          </div>

          <TabsContent value="generations" className="space-y-4">
            <Card className="border-border/50 shadow-lg">
              <CardHeader className="border-b bg-muted/30">
                <div className="flex flex-col lg:flex-row gap-4 items-start lg:items-center justify-between">
                  <div>
                    <CardTitle className="text-2xl">Generation History</CardTitle>
                    <CardDescription>Manage and monitor all timetable generation requests</CardDescription>
                  </div>
                  
                  <Dialog open={isGenerateDialogOpen} onOpenChange={setIsGenerateDialogOpen}>
                    <DialogTrigger asChild>
                      <Button size="lg" className="gap-2 shadow-lg shadow-primary/30 bg-gradient-to-r from-primary to-primary/80 hover:from-primary/90 hover:to-primary/70">
                        {generatingStatus ? (
                          <><Loader2 className="w-5 h-5 animate-spin" /> Generating...</>
                        ) : (
                          <><Zap className="w-5 h-5" /> Generate New Timetable</>
                        )}
                      </Button>
                    </DialogTrigger>
                    <DialogContent className="w-2xl">
                      <DialogHeader>
                        <DialogTitle className="text-2xl flex items-center gap-2">
                          Generate New Timetable
                        </DialogTitle>
                        <DialogDescription>
                          Configure AI parameters for optimal timetable generation for a single major
                        </DialogDescription>
                      </DialogHeader>
                      
                      <form onSubmit={handleGenerate} className="space-y-6 py-4">
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-16">
                          <div className="space-y-2">
                            <Label className="flex items-center gap-2">
                              <Calendar className="w-4 h-4 text-muted-foreground" />
                              Academic Session *
                            </Label>
                            <Select 
                              value={formData.academic_session_id} 
                              onValueChange={(value) => setFormData({ ...formData, academic_session_id: value })}
                            >
                              <SelectTrigger className="h-11">
                                <SelectValue placeholder="Select session" />
                              </SelectTrigger>
                              <SelectContent>
                                {academicSessions.map((session) => (
                                  <SelectItem key={session.id} value={session.id.toString()}>
                                    <div className="flex flex-col">
                                      <span className="font-medium">{session.name}</span>
                                      <span className="text-xs text-muted-foreground">
                                        {new Date(session.start_date).toLocaleDateString()} - {new Date(session.end_date).toLocaleDateString()}
                                      </span>
                                    </div>
                                  </SelectItem>
                                ))}
                              </SelectContent>
                            </Select>
                          </div>

                          <div className="space-y-2">
                            <Label className="flex items-center gap-2">
                              <Users className="w-4 h-4 text-muted-foreground" />
                              Major (Single) *
                            </Label>
                            <Select 
                              value={formData.major_id} 
                              onValueChange={(value) => setFormData({ ...formData, major_id: value })}
                            >
                              <SelectTrigger className="h-11">
                                <SelectValue placeholder="Select one major" />
                              </SelectTrigger>
                              <SelectContent>
                                {majors.map((major) => (
                                  <SelectItem key={major.id} value={major.id.toString()}>
                                    <div className="flex items-center gap-2">
                                      <Badge variant="outline">{major.code}</Badge>
                                      {major.name}
                                    </div>
                                  </SelectItem>
                                ))}
                              </SelectContent>
                            </Select>
                          </div>
                        </div>
                        
                        <Separator />

                        <div className="space-y-4">
                          <Label className="text-base font-semibold flex items-center gap-2">
                            <Settings className="w-4 h-4" />
                            Algorithm Configuration
                          </Label>

                          <div className="flex flex-col gap-4">
                            <div className="space-y-2">
                              <Label className="text-sm">Generation Mode</Label>
                              <Select 
                                value={formData.generation_mode} 
                                onValueChange={(value) => setFormData({ ...formData, generation_mode: value })}
                              >
                                <SelectTrigger>
                                  <SelectValue />
                                </SelectTrigger>
                                <SelectContent>
                                  <SelectItem value="full_generation">
                                    <div className="flex flex-col items-start">
                                      <span className="font-medium">Full Generation</span>
                                      <span className="text-xs text-muted-foreground">Start from scratch</span>
                                    </div>
                                  </SelectItem>
                                  <SelectItem value="partial_update">
                                    <div className="flex flex-col items-start">
                                      <span className="font-medium">Partial Update</span>
                                      <span className="text-xs text-muted-foreground">Update existing</span>
                                    </div>
                                  </SelectItem>
                                  <SelectItem value="conflict_resolution">
                                    <div className="flex flex-col items-start">
                                      <span className="font-medium">Conflict Resolution</span>
                                      <span className="text-xs text-muted-foreground">Fix conflicts only</span>
                                    </div>
                                  </SelectItem>
                                </SelectContent>
                              </Select>
                            </div>

                            <div className="space-y-2">
                              <Label className="text-sm">Algorithm</Label>
                              <Select 
                                value={formData.algorithm_choice} 
                                onValueChange={(value) => setFormData({ ...formData, algorithm_choice: value })}
                              >
                                <SelectTrigger>
                                  <SelectValue />
                                </SelectTrigger>
                                <SelectContent>
                                  <SelectItem value="or_tools">
                                    <div className="flex flex-col items-start">
                                      <div className="flex items-center gap-2">
                                        <span className="font-medium">OR-Tools (Recommended)</span>
                                      </div>
                                      <span className="text-xs text-muted-foreground">Constraint-based, 0 conflicts guaranteed</span>
                                    </div>
                                  </SelectItem>
                                  <SelectItem value="genetic_algorithm">
                                    <div className="flex flex-col items-start">
                                      <span className="font-medium">Genetic Algorithm</span>
                                      <span className="text-xs text-muted-foreground">Legacy method</span>
                                    </div>
                                  </SelectItem>
                                  <SelectItem value="simulated_annealing">
                                    <div className="flex flex-col items-start">
                                      <span className="font-medium">Simulated Annealing</span>
                                      <span className="text-xs text-muted-foreground">Legacy method</span>
                                    </div>
                                  </SelectItem>
                                </SelectContent>
                              </Select>
                            </div>

                            <div className="space-y-2">
                              <Label className="text-sm">Priority Mode</Label>
                              <Select 
                                value={formData.priority_mode} 
                                onValueChange={(value) => setFormData({ ...formData, priority_mode: value })}
                              >
                                <SelectTrigger>
                                  <SelectValue />
                                </SelectTrigger>
                                <SelectContent>
                                  <SelectItem value="balance_workload">
                                    <div className="flex items-center gap-2">
                                      <Target className="w-3 h-3" />
                                      Balance Workload
                                    </div>
                                  </SelectItem>
                                  <SelectItem value="minimize_conflicts">
                                    <div className="flex items-center gap-2">
                                      <AlertTriangle className="w-3 h-3" />
                                      Minimize Conflicts
                                    </div>
                                  </SelectItem>
                                  <SelectItem value="maximize_efficiency">
                                    <div className="flex items-center gap-2">
                                      <Zap className="w-3 h-3" />
                                      Maximize Efficiency
                                    </div>
                                  </SelectItem>
                                </SelectContent>
                              </Select>
                            </div>
                          </div>
                        </div>

                        <DialogFooter className="gap-2">
                          <Button type="button" variant="outline" onClick={handleCloseDialog}>
                            Cancel
                          </Button>
                          <Button type="submit" className="gap-2" disabled={!formData.major_id}>
                            <Play className="w-4 h-4" />
                            Start Generation
                          </Button>
                        </DialogFooter>
                      </form>
                    </DialogContent>
                  </Dialog>
                </div>
              </CardHeader>

              <CardContent className="p-0">
                {/* Advanced Filters */}
                <div className="p-4 border-b bg-muted/10">
                  <div className="flex flex-col lg:flex-row gap-3">
                    <div className="relative flex-1">
                      <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                      <Input
                        placeholder="Search by session name or ID..."
                        className="pl-10 h-11 bg-background"
                        value={searchQuery}
                        onChange={(e) => setSearchQuery(e.target.value)}
                      />
                    </div>
                    
                    <Select value={statusFilter} onValueChange={setStatusFilter}>
                      <SelectTrigger className="w-full lg:w-[180px] h-11">
                        <Filter className="w-4 h-4 mr-2" />
                        <SelectValue placeholder="Filter by status" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="all">All Statuses</SelectItem>
                        <SelectItem value="completed">Completed</SelectItem>
                        <SelectItem value="processing">Processing</SelectItem>
                        <SelectItem value="queued">Queued</SelectItem>
                        <SelectItem value="failed">Failed</SelectItem>
                      </SelectContent>
                    </Select>

                    <Button variant="outline" className="h-11 gap-2">
                      <Download className="w-4 h-4" />
                      Export
                    </Button>
                  </div>
                </div>

                {/* Table */}
                {loading ? (
                  <div className="p-12 text-center">
                    <Loader2 className="w-8 h-8 mx-auto mb-4 animate-spin text-primary" />
                    <p className="text-muted-foreground">Loading generations...</p>
                  </div>
                ) : filteredGenerations.length === 0 ? (
                  <div className="p-12 text-center">
                    <Sparkles className="w-12 h-12 mx-auto mb-4 text-muted-foreground/50" />
                    <h3 className="text-lg font-semibold mb-2">No Generations Found</h3>
                    <p className="text-muted-foreground mb-4">Start generating your first optimized timetable</p>
                    <Button onClick={() => setIsGenerateDialogOpen(true)} className="gap-2">
                      <Play className="w-4 h-4" />
                      Create First Generation
                    </Button>
                  </div>
                ) : (
                  <div className="overflow-x-auto">
                    <Table>
                      <TableHeader>
                        <TableRow className="bg-muted/30 hover:bg-muted/30">
                          <TableHead className="font-semibold">Generation ID</TableHead>
                          <TableHead className="font-semibold">Session</TableHead>
                          <TableHead className="font-semibold">Major</TableHead>
                          <TableHead className="font-semibold">Algorithm</TableHead>
                          <TableHead className="font-semibold">Status</TableHead>
                          <TableHead className="font-semibold text-center">Schedules</TableHead>
                          <TableHead className="font-semibold text-center">Conflicts</TableHead>
                          <TableHead className="font-semibold text-right">Actions</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {filteredGenerations.map((gen) => (
                          <TableRow key={gen.id} className="hover:bg-muted/50 transition-colors">
                            <TableCell>
                              <div className="flex flex-col">
                                <code className="text-xs font-mono bg-muted px-2 py-1 rounded">
                                  {gen.generation_id?.substring(0, 8)}...
                                </code>
                                <span className="text-xs text-muted-foreground mt-1">
                                  {new Date(gen.created_at).toLocaleDateString()}
                                </span>
                              </div>
                            </TableCell>
                            <TableCell className="font-medium">{gen.academic_session_name}</TableCell>
                            <TableCell>
                              <Badge variant="outline" className="font-normal">
                                {getMajorName(gen.selected_majors)}
                              </Badge>
                            </TableCell>
                            <TableCell>
                              <Badge variant="secondary" className="capitalize font-normal">
                                {gen.algorithm_choice}
                              </Badge>
                            </TableCell>
                            <TableCell>{getStatusBadge(gen.status)}</TableCell>
                            <TableCell className="text-center">
                              <div className="flex items-center justify-center gap-1">
                                <BookOpen className="w-3 h-3 text-muted-foreground" />
                                <span className="font-semibold">{gen.total_schedules_created || 0}</span>
                              </div>
                            </TableCell>
                            <TableCell className="text-center">
                              {gen.unresolved_conflicts > 0 ? (
                                <Badge variant="destructive" className="gap-1">
                                  <AlertTriangle className="w-3 h-3" />
                                  {gen.unresolved_conflicts}
                                </Badge>
                              ) : (
                                <div className="flex flex-col items-center gap-1">
                                  <Badge className="bg-green-100 text-green-700 gap-1">
                                    <CheckCircle2 className="w-3 h-3" />
                                    0
                                  </Badge>
                                  {gen.algorithm_choice === 'or_tools' && (
                                    <span className="text-xs text-green-600">Constraint-based</span>
                                  )}
                                </div>
                              )}
                            </TableCell>
                            
                            <TableCell>
                              <div className="flex items-center justify-end gap-1">
                                <Button
                                  variant="ghost"
                                  size="sm"
                                  onClick={() => handleViewSchedules(gen)}
                                  className="text-blue-600 hover:text-blue-700 hover:bg-blue-50"
                                  title="View Schedules"
                                >
                                  <Eye className="h-4 w-4" />
                                </Button>
                                <Button
                                  variant="ghost"
                                  size="sm"
                                  onClick={() => handleViewCalendar(gen)}
                                  className="text-purple-600 hover:text-purple-700 hover:bg-purple-50"
                                  title="View Calendar"
                                >
                                  <Calendar className="h-4 w-4" />
                                </Button>
                                {gen.status === "completed" && gen.unresolved_conflicts === 0 && (
                                  <Button
                                    variant="ghost"
                                    size="sm"
                                    onClick={() => handlePublish(gen.generation_id)}
                                    className="text-green-600 hover:text-green-700 hover:bg-green-50"
                                    title="Publish Timetable"
                                  >
                                    <CheckCircle2 className="h-4 w-4" />
                                  </Button>
                                )}
                                <Button
                                  variant="ghost"
                                  size="sm"
                                  onClick={() => handleDeleteGeneration(gen.generation_id)}
                                  className="text-red-600 hover:text-red-700 hover:bg-red-50"
                                  title="Delete"
                                >
                                  <Trash2 className="h-4 w-4" />
                                </Button>
                              </div>
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="schedules" className="space-y-4">
            {selectedGeneration && selectedGeneration.unresolved_conflicts === 0 && selectedGeneration.algorithm_choice === 'or_tools' && (
              <Alert className="bg-gradient-to-r from-green-50 to-emerald-50 border-green-200">
                <CheckCircle2 className="h-5 w-5 text-green-600" />
                <AlertTitle className="text-green-800 font-semibold">Perfect Timetable Generated!</AlertTitle>
                <AlertDescription className="text-green-700">
                  This timetable was generated using the Advanced OR-Tools CP-SAT solver with <strong>zero conflicts</strong>. 
                  All constraints including lecture→tutorial sequencing, lab group alternation, teacher availability, and classroom optimization were satisfied.
                </AlertDescription>
              </Alert>
            )}
            
            <Card className="border-border/50 shadow-lg">
              <CardHeader className="border-b bg-muted/30">
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle className="text-xl">
                      Generated Schedules - {selectedGeneration?.academic_session_name}
                    </CardTitle>
                    <CardDescription>
                      {sessions.length} sessions • {getMajorName(selectedGeneration?.selected_majors)}
                    </CardDescription>
                  </div>
                  <Button variant="outline" onClick={handleBackToGenerations} className="gap-2">
                    <ChevronRight className="w-4 h-4 rotate-180" />
                    Back
                  </Button>
                </div>
              </CardHeader>

              <CardContent className="p-6">
                {sessions.length === 0 ? (
                  <div className="text-center py-12 text-muted-foreground">
                    <BookOpen className="w-12 h-12 mx-auto mb-4 opacity-50" />
                    <p>No schedules found for this generation</p>
                  </div>
                ) : (
                  <ScrollArea className="h-[600px]">
                    <Table>
                      <TableHeader className="sticky top-0 bg-background z-10">
                        <TableRow>
                          <TableHead>Date</TableHead>
                          <TableHead>Time</TableHead>
                          <TableHead>Type</TableHead>
                          <TableHead>Module</TableHead>
                          <TableHead>Professor</TableHead>
                          <TableHead>Classroom</TableHead>
                          <TableHead>Status</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {sessions.map((schedule) => (
                          <TableRow key={schedule.id}>
                            <TableCell className="font-medium">
                              {new Date(schedule.date).toLocaleDateString('en-US', { 
                                weekday: 'short', 
                                month: 'short', 
                                day: 'numeric' 
                              })}
                            </TableCell>
                            <TableCell className="font-mono text-sm">
                              <div className="flex items-center gap-1">
                                <Clock className="w-3 h-3 text-muted-foreground" />
                                {schedule.start_time} - {schedule.end_time}
                              </div>
                            </TableCell>
                            <TableCell>
                              <Badge variant="outline" className="capitalize">
                                {schedule.session_type}
                              </Badge>
                            </TableCell>
                            <TableCell className="font-medium">{schedule.module_name}</TableCell>
                            <TableCell>
                              <div className="flex items-center gap-1">
                                <Users className="w-3 h-3 text-muted-foreground" />
                                {schedule.professor_name}
                              </div>
                            </TableCell>
                            <TableCell>
                              <div className="flex items-center gap-1">
                                <MapPin className="w-3 h-3 text-muted-foreground" />
                                {schedule.classroom_name}
                              </div>
                            </TableCell>
                            <TableCell>
                              <Badge 
                                variant="outline" 
                                className={schedule.status === "confirmed" ? "bg-green-50 text-green-700 border-green-200" : ""}
                              >
                                {schedule.status}
                              </Badge>
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </ScrollArea>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="calendar" className="space-y-4">
            {selectedGeneration && selectedGeneration.unresolved_conflicts === 0 && selectedGeneration.algorithm_choice === 'or_tools' && (
              <Alert className="bg-gradient-to-r from-green-50 to-emerald-50 border-green-200">
                <CheckCircle2 className="h-5 w-5 text-green-600" />
                <AlertTitle className="text-green-800 font-semibold">Constraint-Based Schedule - Zero Conflicts</AlertTitle>
                <AlertDescription className="text-green-700">
                  This calendar view shows a perfectly optimized schedule with no overlaps, double bookings, or constraint violations.
                </AlertDescription>
              </Alert>
            )}
            
            <Card className="border-border/50 shadow-lg">
              <CardHeader className="border-b bg-muted/30">
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle className="text-xl flex items-center gap-2">
                      <Calendar className="w-5 h-5" />
                      Calendar View - {selectedGeneration?.academic_session_name}
                    </CardTitle>
                    <CardDescription>
                      Visual weekly schedule for {getMajorName(selectedGeneration?.selected_majors)}
                    </CardDescription>
                  </div>
                  <Button variant="outline" onClick={handleBackToGenerations} className="gap-2">
                    <ChevronRight className="w-4 h-4 rotate-180" />
                    Back
                  </Button>
                </div>
              </CardHeader>

              <CardContent className="p-6">
                {sessions.length > 0 ? (
                  <ScheduleCalendar 
                    sessions={sessions.map(s => ({
                      id: s.id.toString(),
                      moduleId: s.module_id?.toString() || "",
                      moduleName: s.module_name || "Unknown Module",
                      type: s.session_type as any,
                      professorId: s.professor_id?.toString() || "",
                      professorName: s.professor_name || "TBD",
                      roomId: s.classroom_id?.toString() || "",
                      roomName: s.classroom_name || "TBD",
                      groupName: s.group_name || "All",
                      date: s.date,
                      startTime: s.start_time,
                      endTime: s.end_time,
                      duration: 2,
                      status: s.status === "confirmed" ? "scheduled" : "pending"
                    }))}
                  />
                ) : (
                  <div className="text-center py-12 text-muted-foreground">
                    <Calendar className="w-12 h-12 mx-auto mb-4 opacity-50" />
                    <p>No schedules available to display</p>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="conflicts" className="space-y-4">
            {selectedGeneration ? (
              <ConflictsManager 
                generationId={selectedGeneration.generation_id}
                onBack={handleBackToGenerations}
                onConflictsResolved={() => {
                  fetchGenerations()
                }}
              />
            ) : (
              <Card>
                <CardContent className="flex items-center justify-center py-12">
                  <div className="text-center">
                    <AlertTriangle className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
                    <p className="text-muted-foreground">No generation selected</p>
                  </div>
                </CardContent>
              </Card>
            )}
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}
