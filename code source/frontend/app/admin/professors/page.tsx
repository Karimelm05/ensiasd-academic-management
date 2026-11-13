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
import { Plus, Search, Edit, Trash2, Users, UserCheck, Clock, BriefcaseIcon, Loader2 } from "lucide-react"
import { cn } from "@/lib/utils"
import { createProfessor, getAllProfessors, getAllProfessorTypes, updateProfessor, deleteProfessor, ApiError } from "@/lib/api"
import { useToast } from "@/hooks/use-toast"

export default function ProfessorsPage() {
  const { toast } = useToast()
  const [searchQuery, setSearchQuery] = useState("")
  const [isAddDialogOpen, setIsAddDialogOpen] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [professors, setProfessors] = useState<any[]>([])
  const [professorTypes, setProfessorTypes] = useState<any[]>([])
  const [editingProfessor, setEditingProfessor] = useState<any | null>(null)
  const [isDeleteLoading, setIsDeleteLoading] = useState<number | null>(null)
  const [temporaryPassword, setTemporaryPassword] = useState<string | null>(null)
  const [showPasswordDialog, setShowPasswordDialog] = useState(false)
  const [formData, setFormData] = useState({
    firstName: "",
    lastName: "",
    email: "",
    grade: "",
    office: "",
    hiringDate: "",
    professorTypeId: "",
  })

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const [professorsData, typesData] = await Promise.all([
        getAllProfessors(),
        getAllProfessorTypes(),
      ])
      setProfessors(professorsData)
      setProfessorTypes(typesData)
    } catch (error) {
      console.error("Error loading data:", error)
      toast({
        title: "Error",
        description: "Error loading data",
        variant: "destructive",
      })
    }
  }

  const filteredProfessors = professors.filter((professor) =>
    professor.name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
    professor.email?.toLowerCase().includes(searchQuery.toLowerCase()) ||
    professor.grade?.toLowerCase().includes(searchQuery.toLowerCase())
  )

  const resetForm = () => {
    setFormData({
      firstName: "",
      lastName: "",
      email: "",
      grade: "",
      office: "",
      hiringDate: "",
      professorTypeId: "",
    })
    setEditingProfessor(null)
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsLoading(true)
    try {
      if (editingProfessor) {
        await updateProfessor(editingProfessor.id, {
          name: `${formData.firstName} ${formData.lastName}`,
          email: formData.email,
          grade: formData.grade || undefined,
          office: formData.office || undefined,
          professor_type_id: parseInt(formData.professorTypeId),
        })
        toast({
          title: "Success",
          description: "Professor updated successfully",
        })
        setIsAddDialogOpen(false)
        resetForm()
      } else {
        const response = await createProfessor({
          first_name: formData.firstName,
          last_name: formData.lastName,
          email: formData.email,
          grade: formData.grade || undefined,
          office: formData.office || undefined,
          hiring_date: formData.hiringDate || undefined,
          professor_type_id: parseInt(formData.professorTypeId),
        })
        
        toast({
          title: "Success",
          description: "Professor created successfully",
        })
        setIsAddDialogOpen(false)
        resetForm()
        
        // Afficher le mot de passe temporaire après fermeture du dialog principal
        if (response?.professor?.temporary_password) {
          setTimeout(() => {
            setTemporaryPassword(response.professor.temporary_password)
            setShowPasswordDialog(true)
          }, 100)
        }
      }
      await loadData()
    } catch (error) {
      const message = error instanceof ApiError ? error.message : "Erreur lors de l'enregistrement"
      toast({
        title: "Erreur",
        description: message,
        variant: "destructive",
      })
    } finally {
      setIsLoading(false)
    }
  }

  const handleEdit = (professor: any) => {
    const nameParts = professor.name?.split(" ") || ["", ""]
    setFormData({
      firstName: nameParts[0] || "",
      lastName: nameParts.slice(1).join(" ") || "",
      email: professor.email || "",
      grade: professor.grade || "",
      office: professor.office || "",
      hiringDate: professor.hiring_date || "",
      professorTypeId: professor.professor_type?.id?.toString() || "",
    })
    setEditingProfessor(professor)
    setIsAddDialogOpen(true)
  }

  const handleDelete = async (professor: any) => {
    if (!window.confirm(`Delete professor ${professor.name}?`)) return

    setIsDeleteLoading(professor.id)
    try {
      await deleteProfessor(professor.id)
      toast({
        title: "Success",
        description: "Professor deleted successfully",
      })
      await loadData()
    } catch (error) {
      const message = error instanceof ApiError ? error.message : "Erreur lors de la suppression"
      toast({
        title: "Erreur",
        description: message,
        variant: "destructive",
      })
    } finally {
      setIsDeleteLoading(null)
    }
  }

  return (
    <div className="min-h-screen bg-background">
      <DashboardHeader title="Manage Professors" subtitle="Create and manage professor accounts" />

      <div className="p-4 lg:p-6 space-y-6 animate-fade-in">
        {/* Stats */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-primary/10 text-primary">
                <Users className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">{professors.length}</div>
                <div className="text-sm text-muted-foreground">Total Professors</div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-blue-100 text-blue-600">
                <UserCheck className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">
                  {[...new Set(professors.map((p) => p.professor_type?.id).filter(Boolean))].length}
                </div>
                <div className="text-sm text-muted-foreground">Types</div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-emerald-100 text-emerald-600">
                <Clock className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">
                  {professors.reduce((acc, p) => acc + (p.total_hours_assigned || 0), 0)}h
                </div>
                <div className="text-sm text-muted-foreground">Heures Totales</div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-violet-100 text-violet-600">
                <BriefcaseIcon className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">
                  {professors.filter((p) => p.grade).length}
                </div>
                <div className="text-sm text-muted-foreground">Avec Grade</div>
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
                    placeholder="Rechercher par nom, email, grade..."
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
                      Add Professor
                    </Button>
                  </DialogTrigger>
                  <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
                    <DialogHeader>
                      <DialogTitle>
                        {editingProfessor ? "Edit Professor" : "Add New Professor"}
                      </DialogTitle>
                    </DialogHeader>
                    <form onSubmit={handleSubmit} className="space-y-4 py-4">
                      <div className="space-y-2">
                        <Label>Prénom *</Label>
                        <Input
                          placeholder="e.g., Ahmed"
                          className="h-10"
                          value={formData.firstName}
                          onChange={(e) => setFormData({ ...formData, firstName: e.target.value })}
                          required
                        />
                      </div>
                      <div className="space-y-2">
                        <Label>Nom *</Label>
                        <Input
                          placeholder="e.g., Benali"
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
                        <Label>Grade (optionnel)</Label>
                        <Input
                          placeholder="e.g., Assistant Professor"
                          className="h-10"
                          value={formData.grade}
                          onChange={(e) => setFormData({ ...formData, grade: e.target.value })}
                        />
                      </div>
                      <div className="space-y-2">
                        <Label>Bureau (optionnel)</Label>
                        <Input
                          placeholder="e.g., Building B, Room 305"
                          className="h-10"
                          value={formData.office}
                          onChange={(e) => setFormData({ ...formData, office: e.target.value })}
                        />
                      </div>
                      <div className="space-y-2">
                        <Label>Date d'embauche (optionnel)</Label>
                        <Input
                          type="date"
                          className="h-10"
                          value={formData.hiringDate}
                          onChange={(e) => setFormData({ ...formData, hiringDate: e.target.value })}
                        />
                      </div>
                      <div className="space-y-2">
                        <Label>Professor Type *</Label>
                        <Select
                          value={formData.professorTypeId}
                          onValueChange={(value) => setFormData({ ...formData, professorTypeId: value })}
                        >
                          <SelectTrigger className="h-10">
                            <SelectValue placeholder="Sélectionner un type" />
                          </SelectTrigger>
                          <SelectContent>
                            {professorTypes.map((type) => (
                              <SelectItem key={type.id} value={type.id.toString()}>
                                {type.name} ({type.max_hours}h max)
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
                          Annuler
                        </Button>
                        <Button type="submit" className="flex-1" disabled={isLoading}>
                          {isLoading ? (
                            <>
                              <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                              {editingProfessor ? "Mise à jour..." : "Création..."}
                            </>
                          ) : (
                            editingProfessor ? "Update" : "Create"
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
                    <TableHead className="font-semibold text-foreground">GRADE</TableHead>
                    <TableHead className="font-semibold text-foreground">TYPE</TableHead>
                    <TableHead className="font-semibold text-foreground">BUREAU</TableHead>
                    <TableHead className="font-semibold text-foreground">HEURES</TableHead>
                    <TableHead className="font-semibold text-foreground text-right">ACTIONS</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredProfessors.length === 0 ? (
                    <TableRow>
                      <TableCell colSpan={7} className="text-center py-8 text-muted-foreground">
                        No professors found
                      </TableCell>
                    </TableRow>
                  ) : (
                    filteredProfessors.map((professor) => (
                      <TableRow key={professor.id} className="table-row-hover">
                        <TableCell className="font-medium">{professor.name}</TableCell>
                        <TableCell className="text-muted-foreground">{professor.email}</TableCell>
                        <TableCell>
                          {professor.grade ? (
                            <Badge variant="outline" className="text-xs">
                              {professor.grade}
                            </Badge>
                          ) : (
                            "-"
                          )}
                        </TableCell>
                        <TableCell>
                          {professor.professor_type ? (
                            <Badge variant="outline" className="text-xs">
                              {professor.professor_type.name}
                            </Badge>
                          ) : (
                            "-"
                          )}
                        </TableCell>
                        <TableCell className="text-muted-foreground">
                          {professor.office || "-"}
                        </TableCell>
                        <TableCell className="text-muted-foreground">
                          {professor.total_hours_assigned || 0}h
                        </TableCell>
                        <TableCell className="text-right">
                          <div className="flex justify-end gap-1">
                            <Button
                              variant="ghost"
                              size="icon"
                              className="h-8 w-8 text-muted-foreground hover:text-foreground"
                              onClick={() => handleEdit(professor)}
                            >
                              <Edit className="w-4 h-4" />
                            </Button>
                            <Button
                              variant="ghost"
                              size="icon"
                              className="h-8 w-8 text-red-500 hover:text-red-600 hover:bg-red-50"
                              onClick={() => handleDelete(professor)}
                              disabled={isDeleteLoading === professor.id}
                            >
                              {isDeleteLoading === professor.id ? (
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
            <DialogTitle>Professor Created - Temporary Password</DialogTitle>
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
              The professor must use this password for their first login and will be prompted to change it.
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

