"use client"

import { useEffect, useMemo, useState } from "react"
import { DashboardHeader } from "@/components/dashboard-header"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Switch } from "@/components/ui/switch"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { AlertCircle, CalendarCheck, Loader2, Plus, Trash2 } from "lucide-react"
import {
  createAcademicSession,
  deleteAcademicSession,
  fetchAcademicSessions,
  fetchActiveAcademicSession,
  updateAcademicSession,
  type AcademicSession,
  type CreateAcademicSessionRequest,
} from "@/lib/api"

function todayISO() {
  return new Date().toISOString().slice(0, 10)
}

function oneYearLaterISO() {
  const now = new Date()
  now.setFullYear(now.getFullYear() + 1)
  return now.toISOString().slice(0, 10)
}

export default function AcademicSessionsPage() {
  const [sessions, setSessions] = useState<AcademicSession[]>([])
  const [activeSession, setActiveSession] = useState<AcademicSession | null>(null)
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [searchQuery, setSearchQuery] = useState("")

  // form
  const [name, setName] = useState("")
  const [academicYear, setAcademicYear] = useState("")
  const [startDate, setStartDate] = useState(todayISO())
  const [endDate, setEndDate] = useState(oneYearLaterISO())
  const [isActive, setIsActive] = useState(false)
  const [sendNotification, setSendNotification] = useState(true)

  useEffect(() => {
    async function load() {
      try {
        setLoading(true)
        const [allSessions, active] = await Promise.all([
          fetchAcademicSessions().catch(() => []),
          fetchActiveAcademicSession().catch(() => null),
        ])
        setSessions(allSessions)
        setActiveSession(active)
      } catch (err) {
        console.error("Failed to load academic sessions:", err)
        setError("Impossible de charger les sessions académiques.")
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const filteredSessions = useMemo(() => {
    const q = searchQuery.toLowerCase()
    return sessions.filter(
      (s) =>
        s.name.toLowerCase().includes(q) ||
        s.academic_year.toLowerCase().includes(q) ||
        s.start_date.includes(q) ||
        s.end_date.includes(q),
    )
  }, [sessions, searchQuery])

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!name) {
      setError("Le nom de la session est obligatoire.")
      return
    }

    setSubmitting(true)
    setError(null)

    try {
      const payload: CreateAcademicSessionRequest = {
        name,
        academic_year: academicYear || name,
        start_date: startDate,
        end_date: endDate,
        is_active: isActive,
        send_notification: sendNotification,
      }

      await createAcademicSession(payload)
      const [allSessions, active] = await Promise.all([
        fetchAcademicSessions().catch(() => []),
        fetchActiveAcademicSession().catch(() => null),
      ])
      setSessions(allSessions)
      setActiveSession(active)

      setName("")
      setAcademicYear("")
      setStartDate(todayISO())
      setEndDate(oneYearLaterISO())
      setIsActive(false)
      setSendNotification(true)
    } catch (err: any) {
      console.error("Failed to create academic session:", err)
      setError(err?.message || "Erreur lors de la création de la session.")
    } finally {
      setSubmitting(false)
    }
  }

  async function handleSetActive(sessionId: number) {
    try {
      await updateAcademicSession(sessionId, { is_active: true })
      const [allSessions, active] = await Promise.all([
        fetchAcademicSessions().catch(() => []),
        fetchActiveAcademicSession().catch(() => null),
      ])
      setSessions(allSessions)
      setActiveSession(active)
    } catch (err: any) {
      console.error("Failed to set active session:", err)
      alert(err?.message || "Impossible d'activer cette session.")
    }
  }

  async function handleDelete(sessionId: number) {
    if (!confirm("Supprimer cette session académique ?")) return
    try {
      await deleteAcademicSession(sessionId)
      const [allSessions, active] = await Promise.all([
        fetchAcademicSessions().catch(() => []),
        fetchActiveAcademicSession().catch(() => null),
      ])
      setSessions(allSessions)
      setActiveSession(active && active.id === sessionId ? null : active)
    } catch (err: any) {
      console.error("Failed to delete academic session:", err)
      alert(err?.message || "Erreur lors de la suppression.")
    }
  }

  return (
    <div className="min-h-screen bg-background">
      <DashboardHeader
        title="Sessions académiques"
        subtitle="Créer, activer et gérer les sessions académiques."
      />

      <div className="p-4 lg:p-6 space-y-6 animate-fade-in">
        {/* Stats */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-primary/10 text-primary">
                <CalendarCheck className="w-5 h-5" />
              </div>
              <div>
                <div className="text-2xl font-bold">{loading ? "..." : sessions.length}</div>
                <div className="text-sm text-muted-foreground">Sessions totales</div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-emerald-100 text-emerald-700">
                <Loader2 className="w-5 h-5 animate-spin-slow" />
              </div>
              <div>
                <div className="text-sm text-muted-foreground">Session active</div>
                <div className="text-lg font-semibold">
                  {activeSession ? activeSession.name : loading ? "..." : "Aucune"}
                </div>
              </div>
            </CardContent>
          </Card>
          <Card className="border-border/50 shadow-sm card-hover">
            <CardContent className="p-4">
              <div className="text-sm text-muted-foreground mb-1">Filtrer</div>
              <Input
                placeholder="Rechercher par nom, année ou date..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
            </CardContent>
          </Card>
        </div>

        {/* Create form */}
        <Card className="border-border/50 shadow-sm">
          <CardContent className="p-6 space-y-6">
            <div className="flex items-center justify-between gap-2 flex-wrap">
              <div>
                <h2 className="text-lg font-semibold">Créer une session académique</h2>
                <p className="text-sm text-muted-foreground">
                  Définissez le nom, l&apos;année académique et les dates. Vous pouvez activer la session dès sa
                  création.
                </p>
              </div>
            </div>

            <form onSubmit={handleSubmit} className="space-y-5">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="name">Nom *</Label>
                  <Input
                    id="name"
                    placeholder="Automne 2025"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    required
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="academicYear">Année académique</Label>
                  <Input
                    id="academicYear"
                    placeholder="2025-2026"
                    value={academicYear}
                    onChange={(e) => setAcademicYear(e.target.value)}
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label>Date de début</Label>
                  <Input
                    type="date"
                    value={startDate}
                    onChange={(e) => setStartDate(e.target.value)}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Date de fin</Label>
                  <Input
                    type="date"
                    value={endDate}
                    onChange={(e) => setEndDate(e.target.value)}
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="flex items-center gap-3 rounded-lg border p-3">
                  <Switch checked={isActive} onCheckedChange={setIsActive} id="is-active" />
                  <div>
                    <Label htmlFor="is-active" className="cursor-pointer">
                      Activer cette session
                    </Label>
                    <p className="text-xs text-muted-foreground">
                      Rend cette session active et désactive les autres.
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-3 rounded-lg border p-3">
                  <Switch
                    checked={sendNotification}
                    onCheckedChange={setSendNotification}
                    id="send-notification"
                  />
                  <div>
                    <Label htmlFor="send-notification" className="cursor-pointer">
                      Envoyer une notification
                    </Label>
                    <p className="text-xs text-muted-foreground">
                      Informe les utilisateurs qu&apos;une nouvelle session est créée.
                    </p>
                  </div>
                </div>
              </div>

              {error && (
                <div className="flex items-center gap-2 text-red-600 text-sm bg-red-50 border border-red-100 p-3 rounded-md">
                  <AlertCircle className="w-4 h-4" />
                  <span>{error}</span>
                </div>
              )}

              <div className="flex justify-end">
                <Button type="submit" disabled={submitting || !name}>
                  {submitting ? (
                    <>
                      <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                      Enregistrement...
                    </>
                  ) : (
                    <>
                      <Plus className="w-4 h-4 mr-2" />
                      Créer la session
                    </>
                  )}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>

        {/* Sessions table */}
        <Card className="border-border/50 shadow-sm">
          <CardContent className="p-4 space-y-4">
            <div>
              <h2 className="text-sm font-semibold">Sessions existantes</h2>
              <p className="text-xs text-muted-foreground">CRUD complet via /academic-sessions.</p>
            </div>

            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Nom</TableHead>
                    <TableHead>Année</TableHead>
                    <TableHead>Début</TableHead>
                    <TableHead>Fin</TableHead>
                    <TableHead>Statut</TableHead>
                    <TableHead className="text-right">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {loading ? (
                    <TableRow>
                      <TableCell colSpan={6} className="text-center py-6 text-muted-foreground">
                        <Loader2 className="w-5 h-5 mr-2 inline-block animate-spin" />
                        Chargement des sessions...
                      </TableCell>
                    </TableRow>
                  ) : filteredSessions.length === 0 ? (
                    <TableRow>
                      <TableCell colSpan={6} className="text-center py-6 text-muted-foreground">
                        Aucune session
                      </TableCell>
                    </TableRow>
                  ) : (
                    filteredSessions.map((s) => (
                      <TableRow key={s.id}>
                        <TableCell className="font-medium">{s.name}</TableCell>
                        <TableCell className="text-muted-foreground">{s.academic_year}</TableCell>
                        <TableCell>{s.start_date}</TableCell>
                        <TableCell>{s.end_date}</TableCell>
                        <TableCell>
                          {s.is_active ? (
                            <Badge variant="default">Active</Badge>
                          ) : (
                            <Badge variant="outline">Inactive</Badge>
                          )}
                        </TableCell>
                        <TableCell className="text-right space-x-2">
                          {!s.is_active && (
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={() => handleSetActive(s.id)}
                            >
                              Activer
                            </Button>
                          )}
                          <Button
                            size="icon"
                            variant="ghost"
                            className="text-red-500 hover:text-red-600 hover:bg-red-50"
                            onClick={() => handleDelete(s.id)}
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





