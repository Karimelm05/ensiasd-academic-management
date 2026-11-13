"use client"

import { useEffect, useState } from "react"
import { DashboardHeader } from "@/components/dashboard-header"
import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Textarea } from "@/components/ui/textarea"
import { AlertCircle, BookOpen, Loader2, Trash2, Edit2 } from "lucide-react"
import {
  fetchElements,
  createElement,
  type Element,
  type CreateElementRequest,
} from "@/lib/api"

export default function ElementsPage() {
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

  useEffect(() => {
    async function load() {
      try {
        setLoading(true)
        const elementsData = await fetchElements().catch(() => [])
        setElements(elementsData)
      } catch (err) {
        console.error("Failed to load elements:", err)
        setError("Failed to load elements.")
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const filteredElements = elements.filter((e) => {
    const q = searchQuery.toLowerCase()
    return (
      e.name.toLowerCase().includes(q) ||
      e.code.toLowerCase().includes(q) ||
      (e.description || "").toLowerCase().includes(q)
    )
  })

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!name || !code) {
      setError("Le nom et le code de l'élément sont obligatoires.")
      return
    }

    setSubmitting(true)
    setError(null)

    try {
      const elementPayload: CreateElementRequest = {
        name,
        code,
        description: description || undefined,
      }
      await createElement(elementPayload)

      // Reload elements list
      const newElements = await fetchElements().catch(() => [])
      setElements(newElements)

      // Reset form
      setCode("")
      setName("")
      setDescription("")
    } catch (err: any) {
      console.error("Failed to create element:", err)
      setError(err?.message || "Erreur lors de la création de l'élément.")
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="min-h-screen bg-background">
      <DashboardHeader
        title="Elements"
        subtitle="Gérer les éléments de modules"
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
                <div className="text-2xl font-bold">{loading ? "..." : elements.length}</div>
                <div className="text-sm text-muted-foreground">Total Elements</div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Create Element form */}
        <Card className="border-border/50 shadow-sm">
          <CardContent className="p-6 space-y-6">
            <div className="flex items-center justify-between gap-2 flex-wrap">
              <div>
                <h2 className="text-lg font-semibold">Créer un nouvel élément</h2>
                <p className="text-sm text-muted-foreground">
                  Les éléments peuvent être associés à des modules.
                </p>
              </div>
            </div>

            <form onSubmit={handleSubmit} className="space-y-5">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="code">Code *</Label>
                  <Input
                    id="code"
                    placeholder="EL-CS201"
                    value={code}
                    onChange={(e) => setCode(e.target.value)}
                    required
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="name">Nom de l&apos;élément *</Label>
                  <Input
                    id="name"
                    placeholder="Data Structures Theory"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    required
                  />
                </div>
              </div>

              <div className="space-y-2">
                <Label htmlFor="description">Description</Label>
                <Textarea
                  id="description"
                  placeholder="Description de l'élément"
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  rows={3}
                />
              </div>

              {error && (
                <div className="flex items-center gap-2 text-red-600 text-sm bg-red-50 border border-red-100 p-3 rounded-md">
                  <AlertCircle className="w-4 h-4" />
                  <span>{error}</span>
                </div>
              )}

              <div className="flex justify-end">
                <Button type="submit" disabled={submitting || !name || !code}>
                  {submitting ? (
                    <>
                      <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                      Enregistrement...
                    </>
                  ) : (
                    "Créer l'élément"
                  )}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>

        {/* Elements table */}
        <Card className="border-border/50 shadow-sm">
          <CardContent className="p-4 space-y-4">
            <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-3">
              <div>
                <h2 className="text-sm font-semibold">Éléments existants</h2>
                <p className="text-xs text-muted-foreground">
                  Liste de tous les éléments disponibles.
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
                    <TableHead>Description</TableHead>
                    <TableHead className="text-right">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {loading ? (
                    <TableRow>
                      <TableCell colSpan={4} className="text-center py-6 text-muted-foreground">
                        <Loader2 className="w-5 h-5 mr-2 inline-block animate-spin" />
                        Chargement des éléments...
                      </TableCell>
                    </TableRow>
                  ) : filteredElements.length === 0 ? (
                    <TableRow>
                      <TableCell colSpan={4} className="text-center py-6 text-muted-foreground">
                        Aucun élément
                      </TableCell>
                    </TableRow>
                  ) : (
                    filteredElements.map((el) => (
                      <TableRow key={el.id}>
                        <TableCell className="font-mono text-primary">{el.code}</TableCell>
                        <TableCell className="font-medium">{el.name}</TableCell>
                        <TableCell className="text-muted-foreground">{el.description || "—"}</TableCell>
                        <TableCell className="text-right">
                          <div className="flex items-center justify-end gap-2">
                            <Button
                              size="icon"
                              variant="ghost"
                              className="text-blue-500 hover:text-blue-600 hover:bg-blue-50"
                            >
                              <Edit2 className="w-4 h-4" />
                            </Button>
                            <Button
                              size="icon"
                              variant="ghost"
                              className="text-red-500 hover:text-red-600 hover:bg-red-50"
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
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
