"use client"

import { useEffect, useMemo, useState } from "react"
import { DashboardHeader } from "@/components/dashboard-header"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Label } from "@/components/ui/label"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Plus, Search, Edit, Trash2, Building2, Users, Monitor, MapPin, Eye, Download, Upload, Filter, MoreHorizontal, ChevronLeft, ChevronRight, Loader2 } from "lucide-react"
import {
  createClassroom,
  deleteClassroom,
  fetchClassrooms,
  updateClassroom,
  type Classroom,
  type CreateClassroomRequest,
} from "@/lib/api"
import { cn } from "@/lib/utils"
import { useToast } from "@/hooks/use-toast"

export default function RoomsPage() {
  const { toast } = useToast()
  const [searchQuery, setSearchQuery] = useState("")
  const [isAddDialogOpen, setIsAddDialogOpen] = useState(false)
  const [editingRoom, setEditingRoom] = useState<Classroom | null>(null)
  const [selectedBuilding, setSelectedBuilding] = useState<string>("all")
  const [selectedType, setSelectedType] = useState<string>("all")
  const [rooms, setRooms] = useState<Classroom[]>([])
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [formError, setFormError] = useState<string | null>(null)

  const [name, setName] = useState("")
  const [capacity, setCapacity] = useState<string>("")
  const [building, setBuilding] = useState("")
  const [equipment, setEquipment] = useState("")

  useEffect(() => {
    async function loadRooms() {
      try {
        setLoading(true)
        const data = await fetchClassrooms()
        setRooms(data)
      } catch (error) {
        console.error("Failed to load rooms:", error)
      } finally {
        setLoading(false)
      }
    }
    loadRooms()
  }, [])

  const filteredRooms = useMemo(() => {
    return rooms.filter((r) => {
      const matchesSearch =
        r.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        (r.building || "").toLowerCase().includes(searchQuery.toLowerCase())
      const matchesBuilding = selectedBuilding === "all" || r.building === selectedBuilding
      const matchesCapacity =
        selectedType === "all" ||
        (selectedType === "small" && (r.capacity || 0) <= 30) ||
        (selectedType === "medium" && (r.capacity || 0) > 30 && (r.capacity || 0) <= 100) ||
        (selectedType === "large" && (r.capacity || 0) > 100)
      return matchesSearch && matchesBuilding && matchesCapacity
    })
  }, [rooms, searchQuery, selectedBuilding, selectedType])

  const getStatusBadge = (room: Classroom) => {
    // Default stub; can be linked to real availability later
    const status = "Available"
    const styles = {
      Available: "bg-emerald-100 text-emerald-700 border-emerald-200",
      Booked: "bg-red-100 text-red-700 border-red-200",
      "Under Maintenance": "bg-amber-100 text-amber-700 border-amber-200",
    }

    return (
      <Badge variant="outline" className={cn("text-xs font-medium", styles[status as keyof typeof styles])}>
        {status}
      </Badge>
    )
  }

  const uniqueBuildings = [...new Set(rooms.map(r => r.building || "").filter(Boolean))]

  function resetForm() {
    setName("")
    setCapacity("")
    setBuilding("")
    setEquipment("")
    setFormError(null)
  }

  async function handleSaveRoom(e: React.FormEvent) {
    e.preventDefault()
    if (!name) {
      setFormError("Le nom de la salle est obligatoire.")
      return
    }
    setSubmitting(true)
    setFormError(null)
    try {
      const payload: CreateClassroomRequest = {
        name,
        capacity: capacity ? Number(capacity) : undefined,
        building: building || undefined,
        equipment: equipment || undefined,
      }

      if (editingRoom) {
        await updateClassroom(editingRoom.id, payload)
      } else {
        await createClassroom(payload)
      }

      const fresh = await fetchClassrooms()
      setRooms(fresh)
      setIsAddDialogOpen(false)
      setEditingRoom(null)
      resetForm()
    } catch (err: any) {
      console.error("Failed to save room:", err)
      setFormError(err?.message || "Erreur lors de l'enregistrement de la salle.")
    } finally {
      setSubmitting(false)
    }
  }

  async function handleDeleteRoom(id: number) {
    if (!confirm("Supprimer cette salle ?")) return
    try {
      await deleteClassroom(id)
      setRooms((prev) => prev.filter((r) => r.id !== id))
    } catch (err: any) {
      console.error("Failed to delete room:", err)
      alert(err?.message || "Erreur lors de la suppression.")
    }
  }

  function openEditDialog(room: Classroom) {
    setEditingRoom(room)
    setName(room.name)
    setCapacity(room.capacity ? String(room.capacity) : "")
    setBuilding(room.building || "")
    setEquipment(room.equipment || "")
    setIsAddDialogOpen(true)
  }

  return (
    <div className="min-h-screen bg-background">
      <DashboardHeader title="Manage Classrooms" subtitle="View, add, or edit university classrooms." />

      <div className="p-4 lg:p-6 space-y-6 animate-fade-in">
        {/* Stats */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-primary/10 text-primary">
                <Building2 className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">{loading ? "..." : rooms.length}</div>
                <div className="text-sm text-muted-foreground">Total Rooms</div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-blue-100 text-blue-600">
                <Users className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">{loading ? "..." : rooms.reduce((acc, r) => acc + (r.capacity || 0), 0)}</div>
                <div className="text-sm text-muted-foreground">Total Capacity</div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-violet-100 text-violet-600">
                <Monitor className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">{loading ? "..." : rooms.filter((r) => (r.equipment || "").toLowerCase().includes("ordinateur")).length}</div>
                <div className="text-sm text-muted-foreground">Laboratories</div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-emerald-100 text-emerald-600">
                <MapPin className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">{uniqueBuildings.length}</div>
                <div className="text-sm text-muted-foreground">Buildings</div>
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
                    placeholder="Search by name, building..."
                    className="pl-10 h-10 bg-muted/30 border-border/50 focus:bg-background"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                  />
                </div>

                <div className="flex items-center gap-2 w-full lg:w-auto">
                  <Dialog
                    open={isAddDialogOpen}
                    onOpenChange={(open) => {
                      setIsAddDialogOpen(open)
                      if (!open) {
                        setEditingRoom(null)
                        resetForm()
                      }
                    }}
                  >
                    <DialogTrigger asChild>
                      <Button className="gap-2 shadow-md shadow-primary/20 ml-2">
                        <Plus className="w-4 h-4" />
                        {editingRoom ? "Modifier la salle" : "Ajouter une salle"}
                      </Button>
                    </DialogTrigger>
                    <DialogContent className="max-w-md">
                      <DialogHeader>
                        <DialogTitle>{editingRoom ? "Modifier la salle" : "Ajouter une salle"}</DialogTitle>
                      </DialogHeader>
                      <form onSubmit={handleSaveRoom} className="space-y-4 py-4">
                        <div className="space-y-2">
                          <Label>Nom de la salle *</Label>
                          <Input
                            placeholder="Amphi A"
                            className="h-10"
                            value={name}
                            onChange={(e) => setName(e.target.value)}
                            required
                          />
                        </div>
                        <div className="grid grid-cols-2 gap-4">
                          <div className="space-y-2">
                            <Label>Capacité</Label>
                            <Input
                              type="number"
                              placeholder="150"
                              className="h-10"
                              value={capacity}
                              onChange={(e) => setCapacity(e.target.value)}
                            />
                          </div>
                          <div className="space-y-2">
                            <Label>Bâtiment</Label>
                            <Input
                              placeholder="Building A"
                              className="h-10"
                              value={building}
                              onChange={(e) => setBuilding(e.target.value)}
                            />
                          </div>
                        </div>
                        <div className="space-y-2">
                          <Label>Équipements</Label>
                          <Input
                            placeholder="Projector, Microphone, Sound System"
                            className="h-10"
                            value={equipment}
                            onChange={(e) => setEquipment(e.target.value)}
                          />
                        </div>

                        {formError && (
                          <p className="text-sm text-red-600 bg-red-50 border border-red-100 rounded-md p-2">
                            {formError}
                          </p>
                        )}

                        <div className="flex gap-2 pt-4">
                          <Button
                            type="button"
                            variant="outline"
                            className="flex-1"
                            onClick={() => {
                              setIsAddDialogOpen(false)
                              setEditingRoom(null)
                              resetForm()
                            }}
                          >
                            Annuler
                          </Button>
                          <Button type="submit" className="flex-1" disabled={submitting}>
                            {submitting ? (
                              <>
                                <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                                Enregistrement...
                              </>
                            ) : editingRoom ? "Mettre à jour" : "Créer"}
                          </Button>
                        </div>
                      </form>
                    </DialogContent>
                  </Dialog>
                </div>
              </div>

              {/* Filter Pills */}
              <div className="flex flex-wrap gap-2 mt-4">
                <Select value={selectedBuilding} onValueChange={setSelectedBuilding}>
                  <SelectTrigger className="w-[150px] h-9 bg-white border-border/50">
                    <SelectValue placeholder="Building" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All Buildings</SelectItem>
                    {uniqueBuildings.map(b => (
                      <SelectItem key={b} value={b}>{b}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>

                <Select value={selectedType} onValueChange={setSelectedType}>
                  <SelectTrigger className="w-[150px] h-9 bg-white border-border/50">
                    <SelectValue placeholder="Capacity" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All Capacities</SelectItem>
                    <SelectItem value="small">1-30</SelectItem>
                    <SelectItem value="medium">31-100</SelectItem>
                    <SelectItem value="large">100+</SelectItem>
                  </SelectContent>
                </Select>

                <Select>
                  <SelectTrigger className="w-[150px] h-9 bg-white border-border/50">
                    <SelectValue placeholder="Type" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All Types</SelectItem>
                    <SelectItem value="amphitheater">Lecture Hall</SelectItem>
                    <SelectItem value="classroom">Seminar Room</SelectItem>
                    <SelectItem value="lab">Lab</SelectItem>
                    <SelectItem value="meeting">Meeting Room</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>

            {/* Table */}
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow className="bg-muted/30 hover:bg-muted/30">
                    <TableHead className="font-semibold text-foreground">CLASSROOM NAME</TableHead>
                    <TableHead className="font-semibold text-foreground">BUILDING</TableHead>
                    <TableHead className="font-semibold text-foreground">CAPACITY</TableHead>
                    <TableHead className="font-semibold text-foreground">EQUIPMENT</TableHead>
                    <TableHead className="font-semibold text-foreground">STATUS</TableHead>
                    <TableHead className="font-semibold text-foreground text-right">ACTIONS</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {loading ? (
                    <TableRow>
                      <TableCell colSpan={6} className="text-center py-8 text-muted-foreground">
                        Loading rooms...
                      </TableCell>
                    </TableRow>
                  ) : filteredRooms.length === 0 ? (
                    <TableRow>
                      <TableCell colSpan={6} className="text-center py-8 text-muted-foreground">
                        No rooms found
                      </TableCell>
                    </TableRow>
                  ) : (
                    filteredRooms.map((room) => (
                    <TableRow key={room.id} className="table-row-hover">
                      <TableCell className="font-medium">{room.name}</TableCell>
                      <TableCell className="text-muted-foreground">{room.building || "N/A"}</TableCell>
                      <TableCell>{room.capacity || "N/A"}</TableCell>
                      <TableCell className="text-muted-foreground">{room.equipment || "Standard"}</TableCell>
                      <TableCell>{getStatusBadge(room)}</TableCell>
                      <TableCell className="text-right">
                        <div className="flex justify-end gap-1">
                      <Button
                        variant="ghost"
                        size="icon"
                        className="h-8 w-8 text-muted-foreground hover:text-foreground"
                        onClick={() => openEditDialog(room)}
                      >
                        <Edit className="w-4 h-4" />
                      </Button>
                      <Button
                        variant="ghost"
                        size="icon"
                        className="h-8 w-8 text-red-500 hover:text-red-600 hover:bg-red-50"
                        onClick={() => handleDeleteRoom(room.id)}
                      >
                        <Trash2 className="w-4 h-4" />
                      </Button>
                        </div>
                      </TableCell>
                    </TableRow>
                  ))
                  )}
                </TableBody>
              </Table>
            </div>

            {/* Pagination */}
            <div className="flex items-center justify-between px-4 py-3 border-t border-border/50">
              <p className="text-sm text-muted-foreground">
                Showing 1 to {filteredRooms.length} of {rooms.length} results
              </p>
              <div className="flex items-center gap-1">
                <Button variant="outline" size="icon" className="h-8 w-8 bg-white border-border/50">
                  <ChevronLeft className="w-4 h-4" />
                </Button>
                <Button variant="default" size="icon" className="h-8 w-8">
                  1
                </Button>
                <Button variant="outline" size="icon" className="h-8 w-8 bg-white border-border/50">
                  2
                </Button>
                <Button variant="outline" size="icon" className="h-8 w-8 bg-white border-border/50">
                  3
                </Button>
                <span className="px-2 text-muted-foreground">...</span>
                <Button variant="outline" size="icon" className="h-8 w-8 bg-white border-border/50">
                  8
                </Button>
                <Button variant="outline" size="icon" className="h-8 w-8 bg-white border-border/50">
                  <ChevronRight className="w-4 h-4" />
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
