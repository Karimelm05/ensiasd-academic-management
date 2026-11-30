"use client"

import { DashboardHeader } from "@/components/dashboard-header"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Switch } from "@/components/ui/switch"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Settings, Bell, Shield, Clock, Save, AlertCircle } from "lucide-react"

export default function SettingsPage() {
  return (
    <div className="min-h-screen">
      <DashboardHeader title="Settings" subtitle="System Configuration" />

      <div className="p-6 space-y-6">
        <Tabs defaultValue="general" className="space-y-6">
          <TabsList>
            <TabsTrigger value="general" className="gap-2">
              <Settings className="w-4 h-4" />
              General
            </TabsTrigger>
            <TabsTrigger value="notifications" className="gap-2">
              <Bell className="w-4 h-4" />
              Notifications
            </TabsTrigger>
            <TabsTrigger value="constraints" className="gap-2">
              <AlertCircle className="w-4 h-4" />
              Constraints
            </TabsTrigger>
            <TabsTrigger value="security" className="gap-2">
              <Shield className="w-4 h-4" />
              Security
            </TabsTrigger>
          </TabsList>

          <TabsContent value="general">
            <Card>
              <CardHeader>
                <CardTitle>General Settings</CardTitle>
                <CardDescription>Application base configuration</CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className="space-y-2">
                    <Label>University Name</Label>
                    <Input defaultValue="Université des Sciences et Technologies" />
                  </div>
                  <div className="space-y-2">
                    <Label>Academic Year</Label>
                    <Input defaultValue="2024-2025" />
                  </div>
                  <div className="space-y-2">
                    <Label>Current Semester</Label>
                    <Input defaultValue="Semester 1" />
                  </div>
                  <div className="space-y-2">
                    <Label>Time Zone</Label>
                    <Input defaultValue="Africa/Algiers (GMT+1)" />
                  </div>
                </div>

                <div className="flex items-center justify-between p-4 rounded-lg border">
                  <div>
                    <p className="font-medium">Maintenance Mode</p>
                    <p className="text-sm text-muted-foreground">Disable access to users</p>
                  </div>
                  <Switch />
                </div>

                <Button className="gap-2">
                  <Save className="w-4 h-4" />
                  Save
                </Button>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="notifications">
            <Card>
              <CardHeader>
                <CardTitle>Notification Settings</CardTitle>
                <CardDescription>Manage alerts and notifications</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {[
                  { title: "Timetable conflicts", desc: "Alert when a conflict is detected" },
                  { title: "Quota exceeded", desc: "Alert when a teacher exceeds their quota" },
                  { title: "New assignments", desc: "Notify teachers of new sessions" },
                  { title: "Schedule changes", desc: "Notify students of changes" },
                  { title: "Exam reminders", desc: "Send reminders before exams" },
                ].map((item, idx) => (
                  <div key={idx} className="flex items-center justify-between p-4 rounded-lg border">
                    <div>
                      <p className="font-medium">{item.title}</p>
                      <p className="text-sm text-muted-foreground">{item.desc}</p>
                    </div>
                    <Switch defaultChecked />
                  </div>
                ))}

                <Button className="gap-2">
                  <Save className="w-4 h-4" />
                  Enregistrer
                </Button>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="constraints">
            <Card>
              <CardHeader>
                <CardTitle>Rules and Constraints</CardTitle>
                <CardDescription>Configure timetable generation rules</CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className="space-y-2">
                    <Label>Permanent Quota (hours/week)</Label>
                    <Input type="number" defaultValue="20" />
                  </div>
                  <div className="space-y-2">
                    <Label>Quota Assistant (heures/semaine)</Label>
                    <Input type="number" defaultValue="10" />
                  </div>
                  <div className="space-y-2">
                    <Label>Équivalence TD (multiplicateur)</Label>
                    <Input type="number" step="0.1" defaultValue="1.5" />
                  </div>
                  <div className="space-y-2">
                    <Label>Lab/Lecture Equivalence</Label>
                    <Input defaultValue="10h Lab = 10h Lecture" disabled />
                  </div>
                </div>

                <div className="space-y-4">
                  <h4 className="font-medium">Hourly Costs (DA)</h4>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div className="space-y-2">
                      <Label>Permanent</Label>
                      <Input type="number" defaultValue="45" />
                    </div>
                    <div className="space-y-2">
                      <Label>Assistant</Label>
                      <Input type="number" defaultValue="35" />
                    </div>
                    <div className="space-y-2">
                      <Label>Vacataire</Label>
                      <Input type="number" defaultValue="25" />
                    </div>
                  </div>
                </div>

                <Button className="gap-2">
                  <Save className="w-4 h-4" />
                  Enregistrer
                </Button>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="security">
            <Card>
              <CardHeader>
                <CardTitle>Security</CardTitle>
                <CardDescription>Security and access settings</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between p-4 rounded-lg border">
                  <div>
                    <p className="font-medium">Two-factor authentication</p>
                    <p className="text-sm text-muted-foreground">Require 2FA for administrators</p>
                  </div>
                  <Switch />
                </div>

                <div className="flex items-center justify-between p-4 rounded-lg border">
                  <div>
                    <p className="font-medium">Journalisation des actions</p>
                    <p className="text-sm text-muted-foreground">Log all admin actions</p>
                  </div>
                  <Switch defaultChecked />
                </div>

                <div className="flex items-center justify-between p-4 rounded-lg border">
                  <div>
                    <p className="font-medium">Expiration de session</p>
                    <p className="text-sm text-muted-foreground">Déconnecter après inactivité</p>
                  </div>
                  <Switch defaultChecked />
                </div>

                <Button className="gap-2">
                  <Save className="w-4 h-4" />
                  Enregistrer
                </Button>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}
