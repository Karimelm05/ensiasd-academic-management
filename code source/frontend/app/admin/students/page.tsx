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
import { Plus, Search, Edit, Trash2, GraduationCap, Users, Mail, Hash, Loader2 } from "lucide-react"
import { cn } from "@/lib/utils"
import { createStudent, getAllStudents, getAllMajors, updateStudent, deleteStudent, ApiError } from "@/lib/api"
import { useToast } from "@/hooks/use-toast"

export default function StudentsPage() {
  const { toast } = useToast()
  const [searchQuery, setSearchQuery] = useState("")
  const [isAddDialogOpen, setIsAddDialogOpen] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [students, setStudents] = useState<any[]>([])
  const [majors, setMajors] = useState<any[]>([])
  const [editingStudent, setEditingStudent] = useState<any | null>(null)
  const [isDeleteLoading, setIsDeleteLoading] = useState<number | null>(null)
  const [temporaryPassword, setTemporaryPassword] = useState<string | null>(null)
  const [showPasswordDialog, setShowPasswordDialog] = useState(false)
  const [formData, setFormData] = useState({
    firstName: "",
    lastName: "",
    email: "",
    studentNumber: "",
    majorId: "",
  })

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const [studentsData, majorsData] = await Promise.all([
        getAllStudents(),
        getAllMajors(),
      ])
      setStudents(studentsData as any)
      setMajors(majorsData as any)
    } catch (error) {
      console.error("Error loading data:", error)
      toast({
        title: "Error",
        description: "Error loading data",
        variant: "destructive",
      })
    }
  }

  const filteredStudents = students.filter((student) =>
    student.name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
    student.email?.toLowerCase().includes(searchQuery.toLowerCase()) ||
    student.student_number?.toLowerCase().includes(searchQuery.toLowerCase())
  )

  const resetForm = () => {
    setFormData({
      firstName: "",
      lastName: "",
      email: "",
      studentNumber: "",
      majorId: "",
    })
    setEditingStudent(null)
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsLoading(true)
    try {
      if (editingStudent) {
        await updateStudent(editingStudent.id, {
          first_name: formData.firstName,
          last_name: formData.lastName,
          email: formData.email,
          student_number: formData.studentNumber || undefined,
          major_id: parseInt(formData.majorId),
        })
        toast({
          title: "Success",
          description: "Student updated successfully",
        })
        setIsAddDialogOpen(false)
        resetForm()
      } else {
        const response = await createStudent({
          first_name: formData.firstName,
          last_name: formData.lastName,
          email: formData.email,
          student_number: formData.studentNumber || undefined,
          major_id: parseInt(formData.majorId),
          auto_enroll: true,
        })
        
        toast({
          title: "Success",
          description: "Student created successfully",
        })
        setIsAddDialogOpen(false)
        resetForm()
        
        // Display the temporary password after closing the main dialog
        if (response?.student?.temporary_password) {
          setTimeout(() => {
            setTemporaryPassword(response.student.temporary_password)
            setShowPasswordDialog(true)
          }, 100)
        }
      }
      await loadData()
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

  const handleEdit = (student: any) => {
    const nameParts = student.name?.split(" ") || ["", ""]
    setFormData({
      firstName: nameParts[0] || "",
      lastName: nameParts.slice(1).join(" ") || "",
      email: student.email || "",
      studentNumber: student.student_number || "",
      majorId: student.major?.id?.toString() || "",
    })
    setEditingStudent(student)
    setIsAddDialogOpen(true)
  }

  const handleDelete = async (student: any) => {
if (!window.confirm(`Delete student ${student.name}?`)) return

    setIsDeleteLoading(student.id)
    try {
      await deleteStudent(student.id)
      toast({
        title: "Success",
        description: "Student deleted successfully",
      })
      await loadData()
    } catch (error) {
      const message = error instanceof ApiError ? error.message : "Error deleting student"
      toast({
        title: "Error",
        description: message,
        variant: "destructive",
      })
    } finally {
      setIsDeleteLoading(null)
    }
  }

  const getMajorName = (majorId: number | null) => {
    if (!majorId) return "Not assigned"
    const major = majors.find((m) => m.id === majorId)
    return major?.name || "Unknown"
  }

  return (
    <div className="min-h-screen bg-background">
      <DashboardHeader title="Manage Students" subtitle="Create and manage student accounts" />

      <div className="p-4 lg:p-6 space-y-6 animate-fade-in">
        {/* Stats */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-primary/10 text-primary">
                <GraduationCap className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">{students.length}</div>
                <div className="text-sm text-muted-foreground">Total Students</div>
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
                  {[...new Set(students.map((s) => s.major?.id).filter(Boolean))].length}
                </div>
                <div className="text-sm text-muted-foreground">Majors</div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-emerald-100 text-emerald-600">
                <Mail className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">
                  {students.filter((s) => s.email).length}
                </div>
                <div className="text-sm text-muted-foreground">Avec Email</div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-violet-100 text-violet-600">
                <Hash className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">
                  {students.filter((s) => s.student_number).length}
                </div>
                <div className="text-sm text-muted-foreground">With Number</div>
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
                    placeholder="Search by name, email, number..."
                    className="pl-10 h-10 bg-muted/30 border-border/50 focus:bg-background"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                  />
                </div>

                <Dialog open={isAddDialogOpen} onOpenChange={(open) => {
                  setIsAddDialogOpen(open)
                  if (!open) resetForm()
                }}>
                  <DialogTrigger asChild>
                    <Button className="gap-2 shadow-md shadow-primary/20">
                      <Plus className="w-4 h-4" />
                      Add a Student
                    </Button>
                  </DialogTrigger>
                  <DialogContent className="max-w-md max-h-[90vh] overflow-y-auto">
                    <DialogHeader>
                      <DialogTitle>
                        {editingStudent ? "Edit Student" : "Add New Student"}
                      </DialogTitle>
                    </DialogHeader>
                    <form onSubmit={handleSubmit} className="space-y-4 py-4">
                      <div className="space-y-2">
                        <Label>First Name *</Label>
                        <Input
                          placeholder="e.g., Fatima"
                          className="h-10"
                          value={formData.firstName}
                          onChange={(e) => setFormData({ ...formData, firstName: e.target.value })}
                          required
                        />
                      </div>
                      <div className="space-y-2">
                        <Label>Last Name *</Label>
                        <Input
                          placeholder="e.g., El Amrani"
                          className="h-10"
                          value={formData.lastName}
                          onChange={(e) => setFormData({ ...formData, lastName: e.target.value })}
                          required
                        />
                      </div>
                      <div className="space-y-2">
                        <Label>Email *</Label>
                        <Input
                          type="email"
                          placeholder="email@university.edu"
                          className="h-10"
                          value={formData.email}
                          onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                          required
                        />
                      </div>
                      <div className="space-y-2">
                        <Label>Student Number (optional)</Label>
                        <Input
                          placeholder="CS2025001"
                          className="h-10"
                          value={formData.studentNumber}
                          onChange={(e) => setFormData({ ...formData, studentNumber: e.target.value })}
                        />
                      </div>
                      <div className="space-y-2">
                        <Label>Major *</Label>
                        <Select
                          value={formData.majorId}
                          onValueChange={(value) => setFormData({ ...formData, majorId: value })}
                        >
                          <SelectTrigger className="h-10">
                            <SelectValue placeholder="Select a major" />
                          </SelectTrigger>
                          <SelectContent>
                            {majors.map((major) => (
                              <SelectItem key={major.id} value={major.id.toString()}>
                                {major.name}
                              </SelectItem>
                            ))}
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
                              {editingStudent ? "Mise à jour..." : "Création..."}
                            </>
                          ) : (
                            <span>{editingStudent ? "Update" : "Create"}</span>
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
                    <TableHead className="font-semibold text-foreground">NOM</TableHead>
                    <TableHead className="font-semibold text-foreground">EMAIL</TableHead>
                    <TableHead className="font-semibold text-foreground">NUMBER</TableHead>
                    <TableHead className="font-semibold text-foreground">MAJOR</TableHead>
                    <TableHead className="font-semibold text-foreground">INSCRIPTIONS</TableHead>
                    <TableHead className="font-semibold text-foreground text-right">ACTIONS</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredStudents.length === 0 ? (
                    <TableRow>
                      <TableCell colSpan={6} className="text-center py-8 text-muted-foreground">
                        No students found
                      </TableCell>
                    </TableRow>
                  ) : (
                    filteredStudents.map((student) => (
                      <TableRow key={student.id} className="table-row-hover">
                        <TableCell className="font-medium">{student.name}</TableCell>
                        <TableCell className="text-muted-foreground">{student.email}</TableCell>
                        <TableCell>
                          {student.student_number ? (
                            <Badge variant="outline" className="text-xs">
                              {student.student_number}
                            </Badge>
                          ) : (
                            "-"
                          )}
                        </TableCell>
                        <TableCell>
                          {student.major ? (
                            <Badge variant="outline" className="text-xs">
                              {student.major.name}
                            </Badge>
                          ) : (
                            "-"
                          )}
                        </TableCell>
                        <TableCell className="text-muted-foreground">
                          {student.enrollment_count || 0} courses
                        </TableCell>
                        <TableCell className="text-right">
                          <div className="flex justify-end gap-1">
                            <Button
                              variant="ghost"
                              size="icon"
                              className="h-8 w-8 text-muted-foreground hover:text-foreground"
                              onClick={() => handleEdit(student)}
                            >
                              <Edit className="w-4 h-4" />
                            </Button>
                            <Button
                              variant="ghost"
                              size="icon"
                              className="h-8 w-8 text-red-500 hover:text-red-600 hover:bg-red-50"
                              onClick={() => handleDelete(student)}
                              disabled={isDeleteLoading === student.id}
                            >
                              {isDeleteLoading === student.id ? (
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

      {/* Dialog pour afficher le mot de passe temporaire */}
      <Dialog open={showPasswordDialog} onOpenChange={setShowPasswordDialog}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>Student Created - Temporary Password</DialogTitle>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <div className="p-4 bg-amber-50 border border-amber-200 rounded-lg">
              <p className="text-sm text-amber-800 mb-2">
                <strong>⚠️ Important :</strong> Notez ce mot de passe temporaire. Il ne sera plus affiché.
              </p>
              <div className="mt-3 p-3 bg-white border border-amber-300 rounded font-mono text-lg text-center select-all">
                {temporaryPassword}
              </div>
            </div>
            <p className="text-sm text-muted-foreground">
              The student must use this password for their first login and will be prompted to change it.
            </p>
            <Button
              onClick={() => {
                navigator.clipboard.writeText(temporaryPassword || "")
                toast({
                  title: "Copié",
                  description: "Mot de passe copié dans le presse-papiers",
                })
              }}
              className="w-full"
            >
              Copier le mot de passe
            </Button>
            <Button
              variant="outline"
              onClick={() => {
                setShowPasswordDialog(false)
                setTemporaryPassword(null)
              }}
              className="w-full"
            >
              Fermer
            </Button>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  )
}

