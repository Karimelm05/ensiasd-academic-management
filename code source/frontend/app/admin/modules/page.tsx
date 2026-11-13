"use client"

import { useEffect, useState } from "react"
import { DashboardHeader } from "@/components/dashboard-header"
import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Switch } from "@/components/ui/switch"
import { Textarea } from "@/components/ui/textarea"
import { AlertCircle, BookOpen, CheckCircle, Loader2, Trash2, Plus, X } from "lucide-react"
import {
  fetchModules,
  fetchMajors,
  fetchProfessors,
  fetchElements,
  createModule,
  createModuleElement,
  deleteModule,
  createElement,
  type Module,
  type Major,
  type Professor,
  type Element,
  type CreateElementRequest,
} from "@/lib/api"

export default function ModulesPage() {
  const [modules, setModules] = useState<Module[]>([])
  const [majors, setMajors] = useState<Major[]>([])
  const [professors, setProfessors] = useState<Professor[]>([])
  const [elements, setElements] = useState<Element[]>([])
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)

  // Search for table
  const [searchQuery, setSearchQuery] = useState("")

  // Form state
  const [code, setCode] = useState("")
  const [name, setName] = useState("")
  const [description, setDescription] = useState("")
  const [credits, setCredits] = useState<string>("")
  const [majorId, setMajorId] = useState<string>("")
  const [hasElement, setHasElement] = useState(false)

  // Hours & professors (common)
  const [coursHours, setCoursHours] = useState<string>("")
  const [tdHours, setTdHours] = useState<string>("")
  const [tpHours, setTpHours] = useState<string>("")
  const [coursProfessorId, setCoursProfessorId] = useState<string>("")
  const [tdProfessorId, setTdProfessorId] = useState<string>("")
  const [tpProfessorId, setTpProfessorId] = useState<string>("")

  // Multiple elements state when module has many elements
  interface ElementFormData {
    elementId: string
    coursHours: string
    tdHours: string
    tpHours: string
    coursProfessorId: string
    tdProfessorId: string
    tpProfessorId: string
  }
  const [elementForms, setElementForms] = useState<ElementFormData[]>([{
    elementId: "",
    coursHours: "",
    tdHours: "",
    tpHours: "",
    coursProfessorId: "",
    tdProfessorId: "",
    tpProfessorId: ""
  }])

  useEffect(() => {
    async function load() {
      try {
        setLoading(true)
        const [modulesData, majorsData, profsData, elementsData] = await Promise.all([
          fetchModules().catch(() => []),
          fetchMajors().catch(() => []),
          fetchProfessors().catch(() => []),
          fetchElements().catch(() => []),
        ])
        setModules(modulesData)
        setMajors(majorsData)
        setProfessors(profsData)
        setElements(elementsData)
      } catch (err) {
        console.error("Failed to load modules data:", err)
        setError("Failed to load modules data.")
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const filteredModules = modules.filter((m) => {
    const q = searchQuery.toLowerCase()
    return (
      m.name.toLowerCase().includes(q) ||
      m.code.toLowerCase().includes(q) ||
      (m.major?.name || "").toLowerCase().includes(q)
    )
  })

  const addElementForm = () => {
    setElementForms([...elementForms, {
      elementId: "",
      coursHours: "",
      tdHours: "",
      tpHours: "",
      coursProfessorId: "",
      tdProfessorId: "",
      tpProfessorId: ""
    }])
  }

  const removeElementForm = (index: number) => {
    if (elementForms.length > 1) {
      setElementForms(elementForms.filter((_, i) => i !== index))
    }
  }

  const updateElementForm = (index: number, field: keyof ElementFormData, value: string) => {
    const newForms = [...elementForms]
    newForms[index] = { ...newForms[index], [field]: value }
    setElementForms(newForms)
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!name || !majorId) {
      setError("Le nom du module et la filière sont obligatoires.")
      return
    }
    if (hasElement) {
      const hasEmptyElement = elementForms.some(form => !form.elementId)
      if (hasEmptyElement) {
        setError("Veuillez sélectionner un élément pour chaque entrée.")
        return
      }
    }

    setSubmitting(true)
    setError(null)

    try {
      const creditsValue = credits ? Number(credits) : undefined

      // 1) Créer le module
      const moduleRes = await createModule({
        name,
        code: code || undefined,
        description: description || undefined,
        credits: creditsValue,
        major_id: Number(majorId),
      })

      const moduleId = moduleRes.module.id

      // 2) Créer les relations module-éléments
      if (hasElement) {
        // Create multiple elements
        for (const form of elementForms) {
          await createModuleElement({
            module_id: moduleId,
            element_id: Number(form.elementId),
            cours_hours: form.coursHours ? Number(form.coursHours) : undefined,
            td_hours: form.tdHours ? Number(form.tdHours) : undefined,
            tp_hours: form.tpHours ? Number(form.tpHours) : undefined,
            priority_level: 3,
            preferred_time_slot: "any",
          })
        }
      } else {
        // Create single module element without specific element
        const ch = coursHours ? Number(coursHours) : undefined
        const th = tdHours ? Number(tdHours) : undefined
        const tph = tpHours ? Number(tpHours) : undefined

        await createModuleElement({
          module_id: moduleId,
          element_id: null,
          cours_hours: ch,
          td_hours: th,
          tp_hours: tph,
          priority_level: 3,
          preferred_time_slot: "any",
        })
      }

      // Recharger la liste des modules
      const newModules = await fetchModules().catch(() => [])
      setModules(newModules)

      // Réinitialiser le formulaire
      setCode("")
      setName("")
      setDescription("")
      setCredits("")
      setMajorId("")
      setHasElement(false)
      setElementForms([{
        elementId: "",
        coursHours: "",
        tdHours: "",
        tpHours: "",
        coursProfessorId: "",
        tdProfessorId: "",
        tpProfessorId: ""
      }])
      setCoursHours("")
      setTdHours("")
      setTpHours("")
      setCoursProfessorId("")
      setTdProfessorId("")
      setTpProfessorId("")
    } catch (err: any) {
      console.error("Failed to create module:", err)
      setError(err?.message || "Erreur lors de la création du module.")
    } finally {
      setSubmitting(false)
    }
  }

  async function handleDeleteModule(id: number) {
    if (!confirm("Are you sure you want to delete this module?")) return
    try {
      await deleteModule(id)
      const newModules = await fetchModules().catch(() => [])
      setModules(newModules)
    } catch (err: any) {
      console.error("Failed to delete module:", err)
      alert(err?.message || "Failed to delete module.")
    }
  }

  return (
    <div className="min-h-screen bg-background">
      <DashboardHeader
        title="Modules & Elements"
        subtitle="Créer des modules et définir leurs volumes horaires et éléments."
      />

      <div className="p-4 lg:p-6 space-y-6 animate-fade-in">
        {/* Stats */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-primary/10 text-primary">
                <BookOpen className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">{loading ? "..." : modules.length}</div>
                <div className="text-sm text-muted-foreground">Total Modules</div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-emerald-100 text-emerald-600">
                <CheckCircle className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold text-emerald-600">
                  {loading ? "..." : majors.length}
                </div>
                <div className="text-sm text-muted-foreground">Majors (Filières)</div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-blue-100 text-blue-600">
                <AlertCircle className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold text-blue-600">
                  {loading ? "..." : elements.length}
                </div>
                <div className="text-sm text-muted-foreground">Éléments disponibles</div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Create Module + Module-Element form */}
        <Card className="border-border/50 shadow-sm">
          <CardContent className="p-6 space-y-6">
            <div className="flex items-center justify-between gap-2 flex-wrap">
              <div>
                <h2 className="text-lg font-semibold">Créer un nouveau module</h2>
                <p className="text-sm text-muted-foreground">
                  Remplissez les informations du module, puis définissez les heures et l'éventuel élément associé.
                </p>
              </div>
            </div>

            <form onSubmit={handleSubmit} className="space-y-5">
              {/* Basic module info */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="code">Code</Label>
                  <Input
                    id="code"
                    placeholder="CS201"
                    value={code}
                    onChange={(e) => setCode(e.target.value)}
                  />
                </div>
                <div className="space-y-2 md:col-span-2">
                  <Label htmlFor="name">Nom du module *</Label>
                  <Input
                    id="name"
                    placeholder="Data Structures"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    required
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="space-y-2">
                  <Label>Filière (Major) *</Label>
                  <Select value={majorId} onValueChange={setMajorId}>
                    <SelectTrigger className="h-10" suppressHydrationWarning>
                      <SelectValue placeholder="Choisir une filière" />
                    </SelectTrigger>
                    <SelectContent suppressHydrationWarning>
                      {majors.map((m) => (
                        <SelectItem key={m.id} value={String(m.id)}>
                          {m.name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2 md:col-span-2 flex items-end">
                  <div className="flex items-center space-x-2">
                    <Switch
                      id="has-element"
                      checked={hasElement}
                      onCheckedChange={(v) => setHasElement(v)}
                    />
                    <Label htmlFor="has-element" className="cursor-pointer">
                      Ce module a plusieurs éléments
                    </Label>
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="space-y-2 md:col-span-2">
                  <Label>Description</Label>
                  <Textarea
                    id="description"
                    placeholder="Description du module"
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    rows={3}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Crédits</Label>
                  <Input
                    id="credits"
                    type="number"
                    min={0}
                    placeholder="6"
                    value={credits}
                    onChange={(e) => setCredits(e.target.value)}
                  />
                </div>
              </div>

              {/* Conditional section for module-element */}
              {hasElement ? (
                <div className="border rounded-lg p-4 space-y-4 bg-muted/40">
                  <div className="flex items-center justify-between">
                    <p className="text-sm font-medium">
                      Ce module a plusieurs éléments. Sélectionnez les éléments existants.
                    </p>
                    <Button
                      type="button"
                      size="sm"
                      variant="outline"
                      onClick={addElementForm}
                    >
                      <Plus className="w-4 h-4 mr-1" />
                      Ajouter un élément
                    </Button>
                  </div>

                  <p className="text-xs text-muted-foreground">
                    Vous pouvez créer de nouveaux éléments depuis la page{" "}
                    <a href="/admin/elements" className="text-primary hover:underline">
                      Éléments
                    </a>
                    .
                  </p>

                  {elementForms.map((form, idx) => (
                    <div key={idx} className="border rounded-lg p-4 space-y-3 bg-background">
                      <div className="flex items-center justify-between">
                        <h4 className="text-sm font-semibold">Élément {idx + 1}</h4>
                        {elementForms.length > 1 && (
                          <Button
                            type="button"
                            size="sm"
                            variant="ghost"
                            onClick={() => removeElementForm(idx)}
                            className="h-8 w-8 p-0 text-red-500 hover:text-red-600 hover:bg-red-50"
                          >
                            <X className="w-4 h-4" />
                          </Button>
                        )}
                      </div>

                      <div className="space-y-2">
                        <Label>Sélectionner un élément *</Label>
                        <Select 
                          value={form.elementId} 
                          onValueChange={(value) => updateElementForm(idx, "elementId", value)}
                        >
                          <SelectTrigger className="h-10" suppressHydrationWarning>
                            <SelectValue placeholder="Choisir un élément" />
                          </SelectTrigger>
                          <SelectContent suppressHydrationWarning>
                            {elements.map((el) => (
                              <SelectItem key={el.id} value={String(el.id)}>
                                {el.code} - {el.name}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>

                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <div className="space-y-2">
                          <Label>Cours (heures)</Label>
                          <Input
                            type="number"
                            min={0}
                            value={form.coursHours}
                            onChange={(e) => updateElementForm(idx, "coursHours", e.target.value)}
                          />
                        </div>
                        <div className="space-y-2">
                          <Label>TD (heures)</Label>
                          <Input
                            type="number"
                            min={0}
                            value={form.tdHours}
                            onChange={(e) => updateElementForm(idx, "tdHours", e.target.value)}
                          />
                        </div>
                        <div className="space-y-2">
                          <Label>TP (heures)</Label>
                          <Input
                            type="number"
                            min={0}
                            value={form.tpHours}
                            onChange={(e) => updateElementForm(idx, "tpHours", e.target.value)}
                          />
                        </div>
                      </div>

                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <div className="space-y-2">
                          <Label>Professeur de cours</Label>
                          <Select
                            value={form.coursProfessorId}
                            onValueChange={(value) => updateElementForm(idx, "coursProfessorId", value)}
                          >
                            <SelectTrigger className="h-10" suppressHydrationWarning>
                              <SelectValue placeholder="Sélectionner" />
                            </SelectTrigger>
                            <SelectContent suppressHydrationWarning>
                              {professors.map((p) => (
                                <SelectItem key={p.id} value={String(p.id)}>
                                  {p.name}
                                </SelectItem>
                              ))}
                            </SelectContent>
                          </Select>
                        </div>
                        <div className="space-y-2">
                          <Label>Professeur de TD</Label>
                          <Select
                            value={form.tdProfessorId}
                            onValueChange={(value) => updateElementForm(idx, "tdProfessorId", value)}
                          >
                            <SelectTrigger className="h-10" suppressHydrationWarning>
                              <SelectValue placeholder="Sélectionner" />
                            </SelectTrigger>
                            <SelectContent suppressHydrationWarning>
                              {professors.map((p) => (
                                <SelectItem key={p.id} value={String(p.id)}>
                                  {p.name}
                                </SelectItem>
                              ))}
                            </SelectContent>
                          </Select>
                        </div>
                        <div className="space-y-2">
                          <Label>Professeur de TP</Label>
                          <Select
                            value={form.tpProfessorId}
                            onValueChange={(value) => updateElementForm(idx, "tpProfessorId", value)}
                          >
                            <SelectTrigger className="h-10" suppressHydrationWarning>
                              <SelectValue placeholder="Sélectionner" />
                            </SelectTrigger>
                            <SelectContent suppressHydrationWarning>
                              {professors.map((p) => (
                                <SelectItem key={p.id} value={String(p.id)}>
                                  {p.name}
                                </SelectItem>
                              ))}
                            </SelectContent>
                          </Select>
                        </div>
                      </div>

                      <p className="text-xs text-muted-foreground">
                        Les sélections d'enseignants (cours/TD/TP) pourront être utilisées ensuite via la page des
                        assignments.
                      </p>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="border rounded-lg p-4 space-y-4 bg-muted/40">
                  <p className="text-sm font-medium">
                    Ce module n'a pas d'élément dédié. Définissez directement les heures et les enseignants.
                  </p>

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div className="space-y-2">
                      <Label>Cours (heures)</Label>
                      <Input
                        type="number"
                        min={0}
                        value={coursHours}
                        onChange={(e) => setCoursHours(e.target.value)}
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>TD (heures)</Label>
                      <Input
                        type="number"
                        min={0}
                        value={tdHours}
                        onChange={(e) => setTdHours(e.target.value)}
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>TP (heures)</Label>
                      <Input
                        type="number"
                        min={0}
                        value={tpHours}
                        onChange={(e) => setTpHours(e.target.value)}
                      />
                    </div>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div className="space-y-2">
                      <Label>Professeur de cours</Label>
                      <Select
                        value={coursProfessorId}
                        onValueChange={setCoursProfessorId}
                      >
                        <SelectTrigger className="h-10" suppressHydrationWarning>
                          <SelectValue placeholder="Sélectionner" />
                        </SelectTrigger>
                        <SelectContent suppressHydrationWarning>
                          {professors.map((p) => (
                            <SelectItem key={p.id} value={String(p.id)}>
                              {p.name}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </div>
                    <div className="space-y-2">
                      <Label>Professeur de TD</Label>
                      <Select
                        value={tdProfessorId}
                        onValueChange={setTdProfessorId}
                      >
                        <SelectTrigger className="h-10" suppressHydrationWarning>
                          <SelectValue placeholder="Sélectionner" />
                        </SelectTrigger>
                        <SelectContent suppressHydrationWarning>
                          {professors.map((p) => (
                            <SelectItem key={p.id} value={String(p.id)}>
                              {p.name}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </div>
                    <div className="space-y-2">
                      <Label>Professeur de TP</Label>
                      <Select
                        value={tpProfessorId}
                        onValueChange={setTpProfessorId}
                      >
                        <SelectTrigger className="h-10" suppressHydrationWarning>
                          <SelectValue placeholder="Sélectionner" />
                        </SelectTrigger>
                        <SelectContent suppressHydrationWarning>
                          {professors.map((p) => (
                            <SelectItem key={p.id} value={String(p.id)}>
                              {p.name}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </div>
                  </div>
                </div>
              )}

              {error && (
                <div className="flex items-center gap-2 text-red-600 text-sm bg-red-50 border border-red-100 p-3 rounded-md">
                  <AlertCircle className="w-4 h-4" />
                  <span>{error}</span>
                </div>
              )}

              <div className="flex justify-end">
                <Button type="submit" disabled={submitting || !name || !majorId}>
                  {submitting ? (
                    <>
                      <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                      Enregistrement...
                    </>
                  ) : (
                    "Créer le module"
                  )}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>

        {/* Modules table */}
        <Card className="border-border/50 shadow-sm">
          <CardContent className="p-4 space-y-4">
            <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-3">
              <div>
                <h2 className="text-sm font-semibold">Modules existants</h2>
                <p className="text-xs text-muted-foreground">
                  Gérés via les endpoints `/modules` et `/module-elements`.
                </p>
              </div>
              <Input
                placeholder="Rechercher par code ou nom..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full md:w-80"
              />
            </div>

            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Code</TableHead>
                    <TableHead>Nom</TableHead>
                    <TableHead>Crédits</TableHead>
                    <TableHead className="text-right">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {loading ? (
                    <TableRow>
                      <TableCell colSpan={4} className="text-center py-6 text-muted-foreground">
                        <Loader2 className="w-5 h-5 mr-2 inline-block animate-spin" />
                        Chargement des modules...
                      </TableCell>
                    </TableRow>
                  ) : filteredModules.length === 0 ? (
                    <TableRow>
                      <TableCell colSpan={4} className="text-center py-6 text-muted-foreground">
                        Aucun module
                      </TableCell>
                    </TableRow>
                  ) : (
                    filteredModules.map((m) => (
                      <TableRow key={m.id}>
                        <TableCell className="font-mono text-primary">{m.code}</TableCell>
                        <TableCell className="font-medium">{m.name}</TableCell>
                        <TableCell>{m.credits ?? "—"}</TableCell>
                        <TableCell className="text-right">
                          <Button
                            size="icon"
                            variant="ghost"
                            className="text-red-500 hover:text-red-600 hover:bg-red-50"
                            onClick={() => handleDeleteModule(m.id)}
                          >
                            <Trash2 className="w-4 h-4" />
                          </Button>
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
