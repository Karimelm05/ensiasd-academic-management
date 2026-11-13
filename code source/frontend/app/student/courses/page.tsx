"use client"

import { useState, useEffect } from "react"
import { DashboardHeader } from "@/components/dashboard-header"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Checkbox } from "@/components/ui/checkbox"
import { User, MapPin, Plus, X } from "lucide-react"
import { getSessionTypeBadgeColor, formatSessionType } from "@/lib/data"
import {
  fetchModules,
  fetchModulesByMajor,
  fetchModuleElements,
  createModuleElement,
  type Module,
  type ModuleElement,
  type CreateModuleElementRequest
} from "@/lib/api"

interface ElementFormData {
  cours_hours: string
  td_hours: string
  tp_hours: string
}

export default function StudentCoursesPage() {
  const [modules, setModules] = useState<Module[]>([])
  const [moduleElements, setModuleElements] = useState<Record<number, ModuleElement[]>>({})
  const [loading, setLoading] = useState(true)
  const [expandedModules, setExpandedModules] = useState<Set<number>>(new Set())
  const [elementForms, setElementForms] = useState<Record<number, ElementFormData[]>>({})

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
        // Initialize with one empty form if no forms exist
        if (!elementForms[moduleId]) {
          setElementForms(prev => ({
            ...prev,
            [moduleId]: [{ cours_hours: "", td_hours: "", tp_hours: "" }]
          }))
        }
      }
      return newSet
    })
  }

  const addElementForm = (moduleId: number) => {
    setElementForms(prev => ({
      ...prev,
      [moduleId]: [
        ...(prev[moduleId] || []),
        { cours_hours: "", td_hours: "", tp_hours: "" }
      ]
    }))
  }

  const removeElementForm = (moduleId: number, index: number) => {
    setElementForms(prev => ({
      ...prev,
      [moduleId]: prev[moduleId].filter((_, i) => i !== index)
    }))
  }

  const updateElementForm = (moduleId: number, index: number, field: keyof ElementFormData, value: string) => {
    setElementForms(prev => ({
      ...prev,
      [moduleId]: prev[moduleId].map((form, i) =>
        i === index ? { ...form, [field]: value } : form
      )
    }))
  }

  const handleSubmitElement = async (moduleId: number, index: number) => {
    const form = elementForms[moduleId]?.[index]
    if (!form) return

    try {
      const payload: CreateModuleElementRequest = {
        module_id: moduleId,
        element_id: null,
        cours_hours: form.cours_hours ? Number(form.cours_hours) : undefined,
        td_hours: form.td_hours ? Number(form.td_hours) : undefined,
        tp_hours: form.tp_hours ? Number(form.tp_hours) : undefined,
        priority_level: 3,
        preferred_time_slot: "any",
      }

      await createModuleElement(payload)

      // Reload elements for this module
      const elements = await fetchModuleElements()
      setModuleElements(prev => ({
        ...prev,
        [moduleId]: elements.filter(el => el.module_id === moduleId)
      }))

      // Clear the form
      removeElementForm(moduleId, index)
    } catch (error) {
      console.error("Failed to create module element:", error)
      alert("Failed to create element. Please try again.")
    }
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
                        Ce module a plusieurs éléments
                      </Label>
                    </div>

                    {/* Display existing elements */}
                    {isExpanded && moduleElements[module.id] && moduleElements[module.id].length > 0 && (
                      <div className="space-y-2 border-t pt-3">
                        <p className="text-xs font-semibold text-muted-foreground">Existing elements:</p>
                        {moduleElements[module.id].map((element, idx) => (
                          <div key={element.id} className="text-xs bg-muted/50 p-2 rounded">
                            <div className="font-medium">Élément {idx + 1}</div>
                            <div className="text-muted-foreground">
                              Cours: {element.cours_hours || 0}h | TD: {element.td_hours || 0}h | TP: {element.tp_hours || 0}h
                            </div>
                          </div>
                        ))}
                      </div>
                    )}

                    {/* Element Forms */}
                    {isExpanded && elementForms[module.id] && (
                      <div className="space-y-3 border-t pt-3">
                        <p className="text-xs font-semibold text-muted-foreground">Add elements:</p>
                        {elementForms[module.id].map((form, idx) => (
                          <div key={idx} className="border rounded-lg p-3 space-y-2 bg-muted/30">
                            <div className="flex items-center justify-between mb-2">
                              <span className="text-xs font-medium">Nouvel élément {idx + 1}</span>
                              {elementForms[module.id].length > 1 && (
                                <Button
                                  size="sm"
                                  variant="ghost"
                                  onClick={() => removeElementForm(module.id, idx)}
                                  className="h-6 w-6 p-0"
                                >
                                  <X className="w-3 h-3" />
                                </Button>
                              )}
                            </div>
                            <div className="grid grid-cols-3 gap-2">
                              <div className="space-y-1">
                                <Label htmlFor={`cours-${module.id}-${idx}`} className="text-xs">
                                  Lectures (h)
                                </Label>
                                <Input
                                  id={`cours-${module.id}-${idx}`}
                                  type="number"
                                  min="0"
                                  placeholder="0"
                                  value={form.cours_hours}
                                  onChange={(e) => updateElementForm(module.id, idx, "cours_hours", e.target.value)}
                                  className="h-8 text-xs"
                                />
                              </div>
                              <div className="space-y-1">
                                <Label htmlFor={`td-${module.id}-${idx}`} className="text-xs">
                                  TD (h)
                                </Label>
                                <Input
                                  id={`td-${module.id}-${idx}`}
                                  type="number"
                                  min="0"
                                  placeholder="0"
                                  value={form.td_hours}
                                  onChange={(e) => updateElementForm(module.id, idx, "td_hours", e.target.value)}
                                  className="h-8 text-xs"
                                />
                              </div>
                              <div className="space-y-1">
                                <Label htmlFor={`tp-${module.id}-${idx}`} className="text-xs">
                                  TP (h)
                                </Label>
                                <Input
                                  id={`tp-${module.id}-${idx}`}
                                  type="number"
                                  min="0"
                                  placeholder="0"
                                  value={form.tp_hours}
                                  onChange={(e) => updateElementForm(module.id, idx, "tp_hours", e.target.value)}
                                  className="h-8 text-xs"
                                />
                              </div>
                            </div>
                            <Button
                              size="sm"
                              onClick={() => handleSubmitElement(module.id, idx)}
                              className="w-full h-7 text-xs"
                            >
                              Create this element
                            </Button>
                          </div>
                        ))}
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => addElementForm(module.id)}
                          className="w-full h-8 text-xs"
                        >
                          <Plus className="w-3 h-3 mr-1" />
                          Add another element
                        </Button>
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

