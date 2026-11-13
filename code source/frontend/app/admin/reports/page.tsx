"use client"

import { DashboardHeader } from "@/components/dashboard-header"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { FileText, Download, Calendar, Users, BookOpen, BarChart3, Printer } from "lucide-react"

export default function ReportsPage() {
  const reportTypes = [
    {
      id: "student-schedule",
      title: "Student Timetable",
      description: "Generate a PDF of the complete timetable for a group or student",
      icon: Calendar,
      color: "text-blue-500 bg-blue-50",
    },
    {
      id: "professor-schedule",
      title: "Professor Timetable",
      description: "Weekly or monthly schedule of a professor with session details",
      icon: Users,
      color: "text-emerald-500 bg-emerald-50",
    },
    {
      id: "workload-summary",
      title: "Workload Summary",
      description: "Summary of hours worked by professor with equivalences and costs",
      icon: BarChart3,
      color: "text-violet-500 bg-violet-50",
    },
    {
      id: "room-usage",
      title: "Room Usage",
      description: "Occupancy rate and room planning by period",
      icon: BookOpen,
      color: "text-amber-500 bg-amber-50",
    },
  ]

  return (
    <div className="min-h-screen">
      <DashboardHeader
        title="Report Generation"
        subtitle="Create detailed reports for timetables and workloads"
      />

      <div className="p-6 space-y-6">
        {/* Quick Generate */}
        <Card>
          <CardHeader>
            <CardTitle>Quick Generation</CardTitle>
            <CardDescription>Select parameters and generate your report</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <div className="space-y-2">
                <Label>Report Type</Label>
                <Select>
                  <SelectTrigger>
                    <SelectValue placeholder="Select" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="student">Student Timetable</SelectItem>
                    <SelectItem value="professor">Professor Timetable</SelectItem>
                    <SelectItem value="workload">Workload</SelectItem>
                    <SelectItem value="rooms">Rooms</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label>Period</Label>
                <Select>
                  <SelectTrigger>
                    <SelectValue placeholder="Select" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="week">This week</SelectItem>
                    <SelectItem value="month">This month</SelectItem>
                    <SelectItem value="semester">This semester</SelectItem>
                    <SelectItem value="custom">Custom</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label>Department</Label>
                <Select>
                  <SelectTrigger>
                    <SelectValue placeholder="All" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All departments</SelectItem>
                    <SelectItem value="informatique">Computer Science</SelectItem>
                    <SelectItem value="mathematiques">Mathematics</SelectItem>
                    <SelectItem value="physique">Physics</SelectItem>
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
                    <SelectItem value="excel">Excel</SelectItem>
                    <SelectItem value="csv">CSV</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>

            <div className="flex gap-2">
              <Button className="gap-2">
                <Download className="w-4 h-4" />
                Generate and Download
              </Button>
              <Button variant="outline" className="gap-2 bg-transparent">
                <Printer className="w-4 h-4" />
                Preview
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Report Types */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {reportTypes.map((report) => (
            <Card key={report.id} className="hover:shadow-md transition-shadow cursor-pointer">
              <CardContent className="p-6">
                <div className="flex items-start gap-4">
                  <div className={`p-3 rounded-xl ${report.color}`}>
                    <report.icon className="w-6 h-6" />
                  </div>
                  <div className="flex-1">
                    <h3 className="font-semibold mb-1">{report.title}</h3>
                    <p className="text-sm text-muted-foreground mb-4">{report.description}</p>
                    <Button variant="outline" size="sm" className="gap-2 bg-transparent">
                      <FileText className="w-4 h-4" />
                      Configurer
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        {/* Recent Reports */}
        <Card>
          <CardHeader>
            <CardTitle>Rapports Récents</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {[
                { name: "Emploi_L3_Info_Semaine_2.pdf", date: "05/01/2025", size: "245 KB" },
                { name: "Charges_Janvier_2025.xlsx", date: "04/01/2025", size: "128 KB" },
                { name: "Planning_Dr_Benali.pdf", date: "03/01/2025", size: "89 KB" },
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
