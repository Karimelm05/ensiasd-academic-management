"use client"

import { useState, useEffect } from "react"
import { DashboardHeader } from "@/components/dashboard-header"
import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Label } from "@/components/ui/label"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Textarea } from "@/components/ui/textarea"
import { Plus, Search, Edit, Trash2, GraduationCap, Users, Calendar, BookOpen, Loader2 } from "lucide-react"
import { cn } from "@/lib/utils"
import { createMajor, getAllMajors, getAllProfessors, updateMajor, deleteMajor, ApiError } from "@/lib/api"
import { useToast } from "@/hooks/use-toast"

export default function MajorsPage() {
  const { toast } = useToast()
  const [searchQuery, setSearchQuery] = useState("")
  const [isAddDialogOpen, setIsAddDialogOpen] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [majors, setMajors] = useState<any[]>([])
  const [professors, setProfessors] = useState<any[]>([])
  const [editingMajor, setEditingMajor] = useState<any | null>(null)
  const [isDeleteLoading, setIsDeleteLoading] = useState<number | null>(null)
  const [formData, setFormData] = useState({
    name: "",
    description: "",
    academic_year: "",
    semester: "",
    // store empty string for "no professor", but never pass empty string to SelectItem
    responsible_professor_id: "",
  })

  useEffect(() => {
    const loadData = async () => {
      try {
        const [majorsData, professorsData] = await Promise.all([
          getAllMajors(),
          getAllProfessors(),
        ])
        setMajors(majorsData)
        setProfessors(professorsData)
      } catch (error) {
        console.error("Error loading data:", error)
        toast({
          title: "Error",
          description: "Error loading data",
          variant: "destructive",
        })
      }
    }
    loadData()
  }, [toast])

  const filteredMajors = majors.filter((major) =>
    major.name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
    major.description?.toLowerCase().includes(searchQuery.toLowerCase()) ||
    major.academic_year?.toLowerCase().includes(searchQuery.toLowerCase())
  )

  const resetForm = () => {
    setFormData({
      name: "",
      description: "",
      academic_year: "",
      semester: "",
      responsible_professor_id: "",
    })
    setEditingMajor(null)
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsLoading(true)
    try {
      if (editingMajor) {
        await updateMajor(editingMajor.id, {
          name: formData.name || undefined,
          description: formData.description || undefined,
          academic_year: formData.academic_year || undefined,
          semester: formData.semester ? parseInt(formData.semester) : undefined,
          responsible_professor_id: formData.responsible_professor_id
            ? parseInt(formData.responsible_professor_id)
            : null,
        })
      } else {
        await createMajor({
          name: formData.name,
          description: formData.description || undefined,
          academic_year: formData.academic_year || undefined,
          semester: formData.semester ? parseInt(formData.semester) : undefined,
          responsible_professor_id: formData.responsible_professor_id
            ? parseInt(formData.responsible_professor_id)
            : undefined,
        })
      }
      toast({
        title: "Success",
        description: editingMajor ? "Major updated successfully" : "Major created successfully",
      })
      setIsAddDialogOpen(false)
      resetForm()
      // Refresh majors list
      const majorsData = await getAllMajors()
      setMajors(majorsData)
    } catch (error) {
      const message = error instanceof ApiError ? error.message : "Error saving data"
      toast({
        title: "Error",
        description: message,
        variant: "destructive",
      })
    } finally {
      setIsLoading(false)
    }
  }

  const getProfessorName = (professorId: number | null) => {
    if (!professorId) return "Not assigned"
    const professor = professors.find((p) => p.id === professorId)
    if (!professor) return "Not assigned"
    const name = professor.name || "Professor"
    const email = professor.email ? ` (${professor.email})` : ""
    return `${name}${email}`
  }

  return (
    <div className="min-h-screen bg-background">
      <DashboardHeader title="Manage Majors" subtitle="Create and manage academic programs" />

      <div className="p-4 lg:p-6 space-y-6 animate-fade-in">
        {/* Stats */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-primary/10 text-primary">
                <GraduationCap className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">{majors.length}</div>
                <div className="text-sm text-muted-foreground">Total Majors</div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-blue-100 text-blue-600">
                <Users className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">
                  {majors.filter((m) => m.responsible_professor_id).length}
                </div>
                <div className="text-sm text-muted-foreground">With Responsible</div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-emerald-100 text-emerald-600">
                <Calendar className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">
                  {[...new Set(majors.map((m) => m.academic_year).filter(Boolean))].length}
                </div>
                <div className="text-sm text-muted-foreground">Academic Years</div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-violet-100 text-violet-600">
                <BookOpen className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">
                  {majors.reduce((acc, m) => acc + (m.total_modules || 0), 0)}
                </div>
                <div className="text-sm text-muted-foreground">Total Modules</div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Table Card */}
        <Card className="border-border/50 shadow-sm">
          <CardContent className="p-0">
            {/* Search & Actions Bar */}
            <div className="p-4 border-b border-border/50">
              <div className="flex flex-col lg:flex-row gap-4 items-start lg:items-center justify-between">
                <div className="relative w-full lg:w-96">
                  <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                  <Input
                    placeholder="Search by name, description, year..."
                    className="pl-10 h-10 bg-muted/30 border-border/50 focus:bg-background"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                  />
                </div>

                <Dialog open={isAddDialogOpen} onOpenChange={setIsAddDialogOpen}>
                  <DialogTrigger asChild>
                    <Button className="gap-2 shadow-md shadow-primary/20">
                      <Plus className="w-4 h-4" />
                      Add Major
                    </Button>
                  </DialogTrigger>
                  <DialogContent className="max-w-md max-h-[90vh] overflow-y-auto">
                    <DialogHeader>
                      <DialogTitle>Add New Major</DialogTitle>
                    </DialogHeader>
                    <form onSubmit={handleSubmit} className="space-y-4 py-4">
                      <div className="space-y-2">
                        <Label>Major Name *</Label>
                        <Input
                          placeholder="e.g., Computer Science"
                          className="h-10"
                          value={formData.name}
                          onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                          required
                        />
                      </div>
                      <div className="space-y-2">
                        <Label>Description (optionnel)</Label>
                        <Textarea
                          placeholder="Program description..."
                          className="min-h-[80px]"
                          value={formData.description}
                          onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                        />
                      </div>
                      <div className="grid grid-cols-2 gap-4">
                        <div className="space-y-2">
                          <Label>Academic Year (optional)</Label>
                          <Input
                            placeholder="2025-2026"
                            className="h-10"
                            value={formData.academic_year}
                            onChange={(e) => setFormData({ ...formData, academic_year: e.target.value })}
                          />
                        </div>
                        <div className="space-y-2">
                          <Label>Semester (optional)</Label>
                          <Input
                            type="number"
                            placeholder="1"
                            className="h-10"
                            min="1"
                            max="2"
                            value={formData.semester}
                            onChange={(e) => setFormData({ ...formData, semester: e.target.value })}
                          />
                        </div>
                      </div>
                      <div className="space-y-2">
                        <Label>Responsible Professor (optional)</Label>
                        <Select
                          // Radix Select does not accept SelectItem with value=""
                          // So we use "none" as a special value for "None"
                          value={formData.responsible_professor_id || "none"}
                          onValueChange={(value) =>
                            setFormData({
                              ...formData,
                              responsible_professor_id: value === "none" ? "" : value,
                            })
                          }
                        >
                          <SelectTrigger className="h-10">
                            <SelectValue placeholder="Select a professor" />
                          </SelectTrigger>
                          <SelectContent>
                            <SelectItem value="none">None</SelectItem>
                            {professors.map((professor) => {
                              const name = professor.name || "Professor"
                              const email = professor.email ? ` (${professor.email})` : ""
                              return (
                                <SelectItem key={professor.id} value={professor.id.toString()}>
                                  {name}
                                  {email}
                                </SelectItem>
                              )
                            })}
                          </SelectContent>
                        </Select>
                      </div>
                      <div className="flex gap-2 pt-4">
                        <Button
                          type="button"
                          variant="outline"
                          className="flex-1"
                          onClick={() => {
                            setIsAddDialogOpen(false)
                            resetForm()
                          }}
                          disabled={isLoading}
                        >
                          Cancel
                        </Button>
                        <Button type="submit" className="flex-1" disabled={isLoading}>
                          {isLoading ? (
                            <>
                              <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                              Creating...
                            </>
                          ) : (
                              editingMajor ? "Update" : "Create"
                          )}
                        </Button>
                      </div>
                    </form>
                  </DialogContent>
                </Dialog>
              </div>
            </div>

            {/* Table */}
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow className="bg-muted/30 hover:bg-muted/30">
                    <TableHead className="font-semibold text-foreground">NAME</TableHead>
                    <TableHead className="font-semibold text-foreground">DESCRIPTION</TableHead>
                    <TableHead className="font-semibold text-foreground">ACADEMIC YEAR</TableHead>
                    <TableHead className="font-semibold text-foreground">SEMESTER</TableHead>
                    <TableHead className="font-semibold text-foreground">RESPONSIBLE</TableHead>
                    <TableHead className="font-semibold text-foreground text-right">ACTIONS</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredMajors.length === 0 ? (
                    <TableRow>
                      <TableCell colSpan={6} className="text-center py-8 text-muted-foreground">
                        No majors found
                      </TableCell>
                    </TableRow>
                  ) : (
                    filteredMajors.map((major) => (
                      <TableRow key={major.id} className="table-row-hover">
                        <TableCell className="font-medium">{major.name}</TableCell>
                        <TableCell className="text-muted-foreground max-w-xs truncate">
                          {major.description || "-"}
                        </TableCell>
                        <TableCell>
                          {major.academic_year ? (
                            <Badge variant="outline" className="text-xs">
                              {major.academic_year}
                            </Badge>
                          ) : (
                            "-"
                          )}
                        </TableCell>
                        <TableCell>
                          {major.semester ? (
                            <Badge variant="outline" className="text-xs">
                              Semester {major.semester}
                            </Badge>
                          ) : (
                            "-"
                          )}
                        </TableCell>
                        <TableCell className="text-muted-foreground">
                          {getProfessorName(major.responsible_professor_id)}
                        </TableCell>
                        <TableCell className="text-right">
                          <div className="flex justify-end gap-1">
                            <Button
                              variant="ghost"
                              size="icon"
                              className="h-8 w-8 text-muted-foreground hover:text-foreground"
                              onClick={() => {
                                setEditingMajor(major)
                                setFormData({
                                  name: major.name || "",
                                  description: major.description || "",
                                  academic_year: major.academic_year || "",
                                  semester: major.semester ? String(major.semester) : "",
                                  responsible_professor_id: major.responsible_professor_id
                                    ? String(major.responsible_professor_id)
                                    : "",
                                })
                                setIsAddDialogOpen(true)
                              }}
                            >
                              <Edit className="w-4 h-4" />
                            </Button>
                            <Button
                              variant="ghost"
                              size="icon"
                              className="h-8 w-8 text-red-500 hover:text-red-600 hover:bg-red-50"
                              disabled={isDeleteLoading === major.id}
                              onClick={async () => {
                                if (!window.confirm(`Delete major "${major.name}"?`)) return
                                try {
                                  setIsDeleteLoading(major.id)
                                  await deleteMajor(major.id)
                                  toast({
                                    title: "Deleted",
                                    description: "Major deleted successfully",
                                  })
                                  const majorsData = await getAllMajors()
                                  setMajors(majorsData)
                                } catch (error) {
                                  const message =
                                    error instanceof ApiError ? error.message : "Error deleting major"
                                  toast({
                                    title: "Error",
                                    description: message,
                                    variant: "destructive",
                                  })
                                } finally {
                                  setIsDeleteLoading(null)
                                }
                              }}
                            >
                              {isDeleteLoading === major.id ? (
                                <Loader2 className="w-4 h-4 animate-spin" />
                              ) : (
                                <Trash2 className="w-4 h-4" />
                              )}
                            </Button>
                          </div>
                        </TableCell>
                      </TableRow>
                    ))
                  )}
                </TableBody>
              </Table>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

