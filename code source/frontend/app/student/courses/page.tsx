"use client"

import { useState, useEffect } from "react"
import { DashboardHeader } from "@/components/dashboard-header"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Label } from "@/components/ui/label"
import { Checkbox } from "@/components/ui/checkbox"
import { User } from "lucide-react"
import { getSessionTypeBadgeColor, formatSessionType } from "@/lib/data"
import {
  fetchModules,
  fetchModulesByMajor,
  fetchModuleElements,
  type Module,
  type ModuleElement
} from "@/lib/api"

export default function StudentCoursesPage() {
  const [modules, setModules] = useState<Module[]>([])
  const [moduleElements, setModuleElements] = useState<Record<number, ModuleElement[]>>({})
  const [loading, setLoading] = useState(true)
  const [expandedModules, setExpandedModules] = useState<Set<number>>(new Set())

  useEffect(() => {
    async function loadModules() {
      try {
        setLoading(true)

        // Get student data from localStorage
        const storedStudent = localStorage.getItem("student")

        let data: Module[] = []

        if (storedStudent) {
          try {
            const parsedStudent = JSON.parse(storedStudent)
            const majorId = parsedStudent.major_id

            if (majorId) {
              data = await fetchModulesByMajor(majorId)
            } else {
              // Fallback if no major (shouldn't happen for valid students)
              data = await fetchModules()
            }
          } catch (e) {
            console.error("Error parsing student data", e)
            data = await fetchModules()
          }
        } else {
          data = await fetchModules()
        }

        setModules(data)

        // Load elements for each module
        const elementsMap: Record<number, ModuleElement[]> = {}
        for (const module of data) {
          try {
            const elements = await fetchModuleElements()
            // Filter elements for this module. Ideally we should have an endpoint for this too but filtering is fine for now
            elementsMap[module.id] = elements.filter(el => el.module_id === module.id)
          } catch (error) {
            console.error(`Failed to load elements for module ${module.id}:`, error)
            elementsMap[module.id] = []
          }
        }
        setModuleElements(elementsMap)
      } catch (error) {
        console.error("Failed to load modules:", error)
      } finally {
        setLoading(false)
      }
    }
    loadModules()
  }, [])

  const toggleModuleExpansion = (moduleId: number) => {
    setExpandedModules(prev => {
      const newSet = new Set(prev)
      if (newSet.has(moduleId)) {
        newSet.delete(moduleId)
      } else {
        newSet.add(moduleId)
      }
      return newSet
    })
  }

  return (
    <div className="min-h-screen">
      <DashboardHeader title="My Courses" subtitle="Modules enrolled this semester" />

      <div className="p-6 space-y-6">
        {/* Modules Grid */}
        {loading ? (
          <div className="text-center py-12 text-muted-foreground">Loading courses...</div>
        ) : modules.length === 0 ? (
          <div className="text-center py-12 text-muted-foreground">No courses enrolled</div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {modules.map((module) => {
              const hasMultipleElements = (moduleElements[module.id]?.length || 0) > 1
              const isExpanded = expandedModules.has(module.id)

              return (
                <Card key={module.id} className="hover:shadow-md transition-shadow">
                  <CardHeader className="pb-3">
                    <div className="flex items-start justify-between">
                      <Badge variant="outline" className="mb-2">
                        {module.code}
                      </Badge>
                      <Badge variant="secondary">{module.credits || 0} credits</Badge>
                    </div>
                    <CardTitle className="text-lg">{module.name}</CardTitle>
                    <CardDescription className="flex items-center gap-1">
                      <User className="w-3 h-3" />
                      {module.major?.name || "N/A"}
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    {module.description && (
                      <p className="text-sm text-muted-foreground">{module.description}</p>
                    )}

                    {/* Has Multiple Elements Checkbox */}
                    <div className="flex items-center space-x-2">
                      <Checkbox
                        id={`module-${module.id}`}
                        checked={isExpanded}
                        onCheckedChange={() => toggleModuleExpansion(module.id)}
                      />
                      <Label
                        htmlFor={`module-${module.id}`}
                        className="text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70 cursor-pointer"
                      >
                        This module has several elements
                      </Label>
                    </div>

                    {/* Display existing elements */}
                    {isExpanded && moduleElements[module.id] && moduleElements[module.id].length > 0 && (
                      <div className="space-y-2 border-t pt-3">
                        <p className="text-xs font-semibold text-muted-foreground">Existing elements:</p>
                        {moduleElements[module.id].map((element, idx) => (
                          <div key={element.id} className="text-xs bg-muted/50 p-2 rounded">
                            <div className="font-medium">Element {idx + 1}</div>
                            <div className="text-muted-foreground">
                              Lecture: {element.cours_hours || 0}h | Tutorial: {element.td_hours || 0}h | Lab: {element.tp_hours || 0}h
                            </div>
                          </div>
                        ))}
                      </div>
                    )}

                  </CardContent>
                </Card>
              )
            })}
          </div>
        )}
      </div>
    </div>
  )
}

