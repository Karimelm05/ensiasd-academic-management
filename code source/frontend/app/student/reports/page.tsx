"use client"

import { DashboardHeader } from "@/components/dashboard-header"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { FileText, Download, Printer } from "lucide-react"

export default function StudentReportsPage() {
  return (
    <div className="min-h-screen">
      <DashboardHeader title="My Reports" subtitle="Download your timetable" />

      <div className="p-6 space-y-6">
        {/* Generate Report */}
        <Card>
          <CardHeader>
            <CardTitle>Generate a Report</CardTitle>
            <CardDescription>Export your timetable in PDF format</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="space-y-2">
                <Label>Période</Label>
                <Select>
                  <SelectTrigger>
                    <SelectValue placeholder="Select" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="week">This week</SelectItem>
                    <SelectItem value="month">This month</SelectItem>
                    <SelectItem value="semester">This semester</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label>Inclure</Label>
                <Select>
                  <SelectTrigger>
                    <SelectValue placeholder="Tout" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All (Lectures, Tutorials, Labs, Exams)</SelectItem>
                    <SelectItem value="courses">Lectures only</SelectItem>
                    <SelectItem value="exams">Exams only</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label>Format</Label>
                <Select>
                  <SelectTrigger>
                    <SelectValue placeholder="PDF" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="pdf">PDF</SelectItem>
                    <SelectItem value="ical">iCalendar (.ics)</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>

            <div className="flex gap-2">
              <Button className="gap-2">
                <Download className="w-4 h-4" />
                Download
              </Button>
              <Button variant="outline" className="gap-2 bg-transparent">
                <Printer className="w-4 h-4" />
                Aperçu
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Recent Downloads */}
        <Card>
          <CardHeader>
            <CardTitle>Recent Downloads</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {[
                { name: "Emploi_du_temps_Semaine_2.pdf", date: "05/01/2025", size: "156 KB" },
                { name: "Planning_Examens_Janvier.pdf", date: "03/01/2025", size: "89 KB" },
              ].map((file, idx) => (
                <div key={idx} className="flex items-center justify-between p-3 rounded-lg border">
                  <div className="flex items-center gap-3">
                    <FileText className="w-5 h-5 text-muted-foreground" />
                    <div>
                      <p className="font-medium text-sm">{file.name}</p>
                      <p className="text-xs text-muted-foreground">
                        {file.date} • {file.size}
                      </p>
                    </div>
                  </div>
                  <Button variant="ghost" size="sm">
                    <Download className="w-4 h-4" />
                  </Button>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
