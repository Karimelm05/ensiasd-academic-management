"use client"

import { useState, useEffect } from "react"
import { DashboardHeader } from "@/components/dashboard-header"
import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Label } from "@/components/ui/label"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger, DialogFooter } from "@/components/ui/dialog"
import { AlertDialog, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription, AlertDialogFooter, AlertDialogHeader, AlertDialogTitle } from "@/components/ui/alert-dialog"
import { Textarea } from "@/components/ui/textarea"
import { Switch } from "@/components/ui/switch"
import { Plus, Search, Edit, Trash2, User, Clock, DollarSign, CheckCircle, AlertCircle, Loader2 } from "lucide-react"
import { 
  fetchProfessorTypes, 
  createProfessorType, 
  updateProfessorType, 
  deleteProfessorType,
  type ProfessorType,
  type CreateProfessorTypeRequest 
} from "@/lib/api"
import { cn } from "@/lib/utils"

export default function ProfessorTypesPage() {
  const [searchQuery, setSearchQuery] = useState("")
  const [isAddDialogOpen, setIsAddDialogOpen] = useState(false)
  const [isEditDialogOpen, setIsEditDialogOpen] = useState(false)
  const [isDeleteDialogOpen, setIsDeleteDialogOpen] = useState(false)
  const [professorTypes, setProfessorTypes] = useState<ProfessorType[]>([])
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [selectedType, setSelectedType] = useState<ProfessorType | null>(null)
  
  // Form state
  const [formData, setFormData] = useState<CreateProfessorTypeRequest>({
    name: "",
    max_hours: 20,
    cours_hours_weight: 1.0,
    td_hours_weight: 1.5,
    tp_hours_weight: 1.0,
    hourly_cost: 0,
    is_vacataire: false,
    description: "",
  })

  useEffect(() => {
    loadProfessorTypes()
  }, [])

  async function loadProfessorTypes() {
    try {
      setLoading(true)
      const data = await fetchProfessorTypes()
      setProfessorTypes(data)
    } catch (error) {
      console.error("Failed to load professor types:", error)
    } finally {
      setLoading(false)
    }
  }

  const filteredTypes = professorTypes.filter(
    (type) => type.name.toLowerCase().includes(searchQuery.toLowerCase())
  )

  const handleOpenAddDialog = () => {
    setFormData({
      name: "",
      max_hours: 20,
      cours_hours_weight: 1.0,
      td_hours_weight: 1.5,
      tp_hours_weight: 1.0,
      hourly_cost: 0,
      is_vacataire: false,
      description: "",
    })
    setIsAddDialogOpen(true)
  }

  const handleOpenEditDialog = (type: ProfessorType) => {
    setSelectedType(type)
    setFormData({
      name: type.name,
      max_hours: type.max_hours,
      cours_hours_weight: type.cours_hours_weight || 1.0,
      td_hours_weight: type.td_hours_weight || 1.5,
      tp_hours_weight: type.tp_hours_weight || 1.0,
      hourly_cost: type.hourly_cost || 0,
      is_vacataire: type.is_vacataire,
      description: type.description || "",
    })
    setIsEditDialogOpen(true)
  }

  const handleOpenDeleteDialog = (type: ProfessorType) => {
    setSelectedType(type)
    setIsDeleteDialogOpen(true)
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!formData.name) return

    setSubmitting(true)
    try {
      if (selectedType) {
        // Update
        await updateProfessorType(selectedType.id, formData)
      } else {
        // Create
        await createProfessorType(formData)
      }
      await loadProfessorTypes()
      setIsAddDialogOpen(false)
      setIsEditDialogOpen(false)
      setSelectedType(null)
      setFormData({
        name: "",
        max_hours: 20,
        cours_hours_weight: 1.0,
        td_hours_weight: 1.5,
        tp_hours_weight: 1.0,
        hourly_cost: 0,
        is_vacataire: false,
        description: "",
      })
    } catch (error: any) {
      console.error("Failed to save professor type:", error)
      alert(error?.message || "Erreur lors de l'enregistrement")
    } finally {
      setSubmitting(false)
    }
  }

  const handleDelete = async () => {
    if (!selectedType) return

    setSubmitting(true)
    try {
      await deleteProfessorType(selectedType.id)
      await loadProfessorTypes()
      setIsDeleteDialogOpen(false)
      setSelectedType(null)
    } catch (error: any) {
      console.error("Failed to delete professor type:", error)
      alert(error?.message || "Erreur lors de la suppression")
    } finally {
      setSubmitting(false)
    }
  }

  const permanentTypes = professorTypes.filter((t) => !t.is_vacataire)
  const vacataireTypes = professorTypes.filter((t) => t.is_vacataire)

  return (
    <div className="min-h-screen bg-background">
      <DashboardHeader 
        title="Types de Professeurs" 
        subtitle="Gérer les catégories et contraintes des enseignants" 
      />

      <div className="p-4 lg:p-6 space-y-6 animate-fade-in">
        {/* Stats */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-primary/10 text-primary">
                <User className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">{loading ? "..." : professorTypes.length}</div>
                <div className="text-sm text-muted-foreground">Total Types</div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-blue-100 text-blue-600">
                <CheckCircle className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold text-blue-600">
                  {loading ? "..." : permanentTypes.length}
                </div>
                <div className="text-sm text-muted-foreground">Permanents</div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-amber-100 text-amber-600">
                <Clock className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold text-amber-600">
                  {loading ? "..." : vacataireTypes.length}
                </div>
                <div className="text-sm text-muted-foreground">Vacataires</div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-emerald-100 text-emerald-600">
                <DollarSign className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold text-emerald-600">
                  {loading ? "..." : professorTypes.length > 0 
                    ? Math.round(professorTypes.reduce((sum, t) => sum + (t.hourly_cost || 0), 0) / professorTypes.length)
                    : 0}
                </div>
                <div className="text-sm text-muted-foreground">Coût moyen/h</div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Actions */}
        <div className="flex flex-col sm:flex-row gap-4 items-center justify-between">
          <div className="relative flex-1 max-w-sm">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground w-4 h-4" />
            <Input
              placeholder="Rechercher un type..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10"
            />
          </div>
          <Dialog open={isAddDialogOpen} onOpenChange={setIsAddDialogOpen}>
            <DialogTrigger asChild>
              <Button onClick={handleOpenAddDialog} className="gap-2 shadow-lg shadow-primary/20 hover:shadow-xl hover:shadow-primary/25 transition-all">
                <Plus className="w-4 h-4" />
                Nouveau Type
              </Button>
            </DialogTrigger>
            <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
              <DialogHeader>
                <DialogTitle>Nouveau Type de Professeur</DialogTitle>
              </DialogHeader>
              <form onSubmit={handleSubmit} className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="name">Nom *</Label>
                    <Input
                      id="name"
                      value={formData.name}
                      onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                      required
                      placeholder="Ex: Professeur Permanent"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="max_hours">Heures max/semaine *</Label>
                    <Input
                      id="max_hours"
                      type="number"
                      value={formData.max_hours}
                      onChange={(e) => setFormData({ ...formData, max_hours: parseInt(e.target.value) || 0 })}
                      required
                      min="1"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-3 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="cours_weight">Poids Cours</Label>
                    <Input
                      id="cours_weight"
                      type="number"
                      step="0.1"
                      value={formData.cours_hours_weight}
                      onChange={(e) => setFormData({ ...formData, cours_hours_weight: parseFloat(e.target.value) || 1.0 })}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="td_weight">Poids TD</Label>
                    <Input
                      id="td_weight"
                      type="number"
                      step="0.1"
                      value={formData.td_hours_weight}
                      onChange={(e) => setFormData({ ...formData, td_hours_weight: parseFloat(e.target.value) || 1.5 })}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="tp_weight">Poids TP</Label>
                    <Input
                      id="tp_weight"
                      type="number"
                      step="0.1"
                      value={formData.tp_hours_weight}
                      onChange={(e) => setFormData({ ...formData, tp_hours_weight: parseFloat(e.target.value) || 1.0 })}
                    />
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="hourly_cost">Coût horaire (DA)</Label>
                    <Input
                      id="hourly_cost"
                      type="number"
                      step="0.01"
                      value={formData.hourly_cost}
                      onChange={(e) => setFormData({ ...formData, hourly_cost: parseFloat(e.target.value) || 0 })}
                    />
                  </div>
                  <div className="space-y-2 flex items-end">
                    <div className="flex items-center space-x-2">
                      <Switch
                        id="is_vacataire"
                        checked={formData.is_vacataire}
                        onCheckedChange={(checked) => setFormData({ ...formData, is_vacataire: checked })}
                      />
                      <Label htmlFor="is_vacataire" className="cursor-pointer">Vacataire</Label>
                    </div>
                  </div>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="description">Description</Label>
                  <Textarea
                    id="description"
                    value={formData.description}
                    onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                    placeholder="Description du type de professeur..."
                    rows={3}
                  />
                </div>

                <DialogFooter>
                  <Button type="button" variant="outline" onClick={() => setIsAddDialogOpen(false)}>
                    Annuler
                  </Button>
                  <Button type="submit" disabled={submitting}>
                    {submitting ? (
                      <>
                        <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                        Enregistrement...
                      </>
                    ) : (
                      "Créer"
                    )}
                  </Button>
                </DialogFooter>
              </form>
            </DialogContent>
          </Dialog>
        </div>

        {/* Table */}
        <Card className="border-border/50 shadow-sm">
          <CardContent className="p-0">
            {loading ? (
              <div className="p-8 text-center text-muted-foreground">
                <Loader2 className="w-8 h-8 mx-auto mb-2 animate-spin" />
                Chargement...
              </div>
            ) : filteredTypes.length === 0 ? (
              <div className="p-8 text-center text-muted-foreground">
                {searchQuery ? "Aucun type trouvé" : "Aucun type de professeur"}
              </div>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Nom</TableHead>
                    <TableHead>Type</TableHead>
                    <TableHead>Heures max</TableHead>
                    <TableHead>Équivalences</TableHead>
                    <TableHead>Coût/h</TableHead>
                    <TableHead className="text-right">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredTypes.map((type) => (
                    <TableRow key={type.id}>
                      <TableCell className="font-medium">{type.name}</TableCell>
                      <TableCell>
                        <Badge variant={type.is_vacataire ? "outline" : "default"} className={cn(
                          type.is_vacataire ? "border-amber-500 text-amber-600" : ""
                        )}>
                          {type.is_vacataire ? "Vacataire" : "Permanent"}
                        </Badge>
                      </TableCell>
                      <TableCell>{type.max_hours}h/semaine</TableCell>
                      <TableCell>
                        <div className="text-sm text-muted-foreground">
                          C: {type.cours_hours_weight || 1.0} | 
                          TD: {type.td_hours_weight || 1.5} | 
                          TP: {type.tp_hours_weight || 1.0}
                        </div>
                      </TableCell>
                      <TableCell>{type.hourly_cost || 0} DA</TableCell>
                      <TableCell className="text-right">
                        <div className="flex justify-end gap-2">
                          <Button
                            variant="ghost"
                            size="icon"
                            onClick={() => handleOpenEditDialog(type)}
                          >
                            <Edit className="w-4 h-4" />
                          </Button>
                          <Button
                            variant="ghost"
                            size="icon"
                            onClick={() => handleOpenDeleteDialog(type)}
                            className="text-red-600 hover:text-red-700 hover:bg-red-50"
                          >
                            <Trash2 className="w-4 h-4" />
                          </Button>
                        </div>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </CardContent>
        </Card>

        {/* Edit Dialog */}
        <Dialog open={isEditDialogOpen} onOpenChange={setIsEditDialogOpen}>
          <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
            <DialogHeader>
              <DialogTitle>Modifier le Type de Professeur</DialogTitle>
            </DialogHeader>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="edit_name">Nom *</Label>
                  <Input
                    id="edit_name"
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    required
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="edit_max_hours">Heures max/semaine *</Label>
                  <Input
                    id="edit_max_hours"
                    type="number"
                    value={formData.max_hours}
                    onChange={(e) => setFormData({ ...formData, max_hours: parseInt(e.target.value) || 0 })}
                    required
                    min="1"
                  />
                </div>
              </div>

              <div className="grid grid-cols-3 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="edit_cours_weight">Poids Cours</Label>
                  <Input
                    id="edit_cours_weight"
                    type="number"
                    step="0.1"
                    value={formData.cours_hours_weight}
                    onChange={(e) => setFormData({ ...formData, cours_hours_weight: parseFloat(e.target.value) || 1.0 })}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="edit_td_weight">Poids TD</Label>
                  <Input
                    id="edit_td_weight"
                    type="number"
                    step="0.1"
                    value={formData.td_hours_weight}
                    onChange={(e) => setFormData({ ...formData, td_hours_weight: parseFloat(e.target.value) || 1.5 })}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="edit_tp_weight">Poids TP</Label>
                  <Input
                    id="edit_tp_weight"
                    type="number"
                    step="0.1"
                    value={formData.tp_hours_weight}
                    onChange={(e) => setFormData({ ...formData, tp_hours_weight: parseFloat(e.target.value) || 1.0 })}
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="edit_hourly_cost">Coût horaire (DA)</Label>
                  <Input
                    id="edit_hourly_cost"
                    type="number"
                    step="0.01"
                    value={formData.hourly_cost}
                    onChange={(e) => setFormData({ ...formData, hourly_cost: parseFloat(e.target.value) || 0 })}
                  />
                </div>
                <div className="space-y-2 flex items-end">
                  <div className="flex items-center space-x-2">
                    <Switch
                      id="edit_is_vacataire"
                      checked={formData.is_vacataire}
                      onCheckedChange={(checked) => setFormData({ ...formData, is_vacataire: checked })}
                    />
                    <Label htmlFor="edit_is_vacataire" className="cursor-pointer">Vacataire</Label>
                  </div>
                </div>
              </div>

              <div className="space-y-2">
                <Label htmlFor="edit_description">Description</Label>
                <Textarea
                  id="edit_description"
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                  rows={3}
                />
              </div>

              <DialogFooter>
                <Button type="button" variant="outline" onClick={() => setIsEditDialogOpen(false)}>
                  Annuler
                </Button>
                <Button type="submit" disabled={submitting}>
                  {submitting ? (
                    <>
                      <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                      Enregistrement...
                    </>
                  ) : (
                    "Enregistrer"
                  )}
                </Button>
              </DialogFooter>
            </form>
          </DialogContent>
        </Dialog>

        {/* Delete Dialog */}
        <AlertDialog open={isDeleteDialogOpen} onOpenChange={setIsDeleteDialogOpen}>
          <AlertDialogContent>
            <AlertDialogHeader>
              <AlertDialogTitle>Supprimer le type de professeur ?</AlertDialogTitle>
              <AlertDialogDescription>
                Êtes-vous sûr de vouloir supprimer "{selectedType?.name}" ? Cette action est irréversible.
              </AlertDialogDescription>
            </AlertDialogHeader>
            <AlertDialogFooter>
              <AlertDialogCancel>Annuler</AlertDialogCancel>
              <AlertDialogAction
                onClick={handleDelete}
                disabled={submitting}
                className="bg-red-600 hover:bg-red-700"
              >
                {submitting ? (
                  <>
                    <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                    Suppression...
                  </>
                ) : (
                  "Supprimer"
                )}
              </AlertDialogAction>
            </AlertDialogFooter>
          </AlertDialogContent>
        </AlertDialog>
      </div>
    </div>
  )
}





