"use client"

import { useEffect, useState } from "react"
import { DashboardHeader } from "@/components/dashboard-header"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { MapPin, BookOpen, Clock } from "lucide-react"
import { fetchProfessorModules, ProfessorModuleAssignment } from "@/lib/api"
import { toast } from "sonner"

export default function ProfessorModulesPage() {
  const [loading, setLoading] = useState(true)
  const [assignments, setAssignments] = useState<ProfessorModuleAssignment[]>([])

  // Todo: Get actual logged-in professor ID.
  const [professorId, setProfessorId] = useState<number | null>(null)

  useEffect(() => {
    // 1. Get professor from localStorage
    try {
      const professorStr = localStorage.getItem("professor")
      if (!professorStr) {
        toast.error("Veuillez vous connecter en tant qu'enseignant")
        // In a real app we would redirect here using router.push('/login')
        setLoading(false)
        return
      }

      const professor = JSON.parse(professorStr)
      if (professor && professor.id) {
        setProfessorId(professor.id)

        // 2. Load modules
        const loadModules = async () => {
          try {
            const data = await fetchProfessorModules(professor.id)
            setAssignments(data)
          } catch (error) {
            toast.error("Error loading modules")
            console.error(error)
          } finally {
            setLoading(false)
          }
        }
        loadModules()
      } else {
        toast.error("Données de connexion invalides")
        setLoading(false)
      }
    } catch (e) {
      console.error("Error parsing user data", e)
      setLoading(false)
    }
  }, [])

  if (loading) {
    return (
      <div className="p-6">
        <div className="flex items-center space-x-4">
          <div className="space-y-2">
            <div className="h-4 w-[250px] bg-gray-200 animate-pulse rounded"></div>
            <div className="h-4 w-[200px] bg-gray-200 animate-pulse rounded"></div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen animate-in fade-in">
      <DashboardHeader title="My Modules" subtitle="Details of modules and elements assigned to you" />

      <div className="p-6 space-y-6">
        {assignments.length === 0 ? (
          <div className="text-center p-12 text-muted-foreground border-2 border-dashed rounded-lg">
            No modules assigned yet.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {assignments.map((assignment, index) => (
              <Card key={assignment.assignment_id} className="hover:shadow-md transition-shadow">
                <CardHeader className="pb-3">
                  <div className="flex items-start justify-between">
                    <div>
                      <CardTitle className="text-lg flex items-center gap-2">
                        <BookOpen className="w-5 h-5 text-primary" />
                        {assignment.element ? assignment.element.name : assignment.module.name}
                      </CardTitle>
                      <CardDescription className="mt-1">
                        {assignment.module.code}
                        {assignment.element && ` • ${assignment.module.name}`}
                      </CardDescription>
                    </div>
                    <Badge variant={assignment.type === 'cours' ? 'default' : 'secondary'}>
                      {assignment.type.toUpperCase()}
                    </Badge>
                  </div>
                </CardHeader>
                <CardContent className="space-y-4">

                  {/* Info Badge */}
                  {assignment.major && (
                    <div className="flex flex-wrap gap-2">
                      <Badge variant="outline" className="font-normal">
                        {assignment.major.name}
                      </Badge>
                      {assignment.major.academic_year && (
                        <Badge variant="outline" className="font-normal">
                          {assignment.major.academic_year}
                        </Badge>
                      )}
                    </div>
                  )}

                  <div className="pt-4 border-t flex justify-between items-center text-sm">
                    <div className="flex items-center gap-2 text-muted-foreground">
                      <Clock className="w-4 h-4" />
                      <span>Hourly Volume:</span>
                    </div>
                    <span className="font-semibold">{assignment.hours}h</span>
                  </div>

                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
