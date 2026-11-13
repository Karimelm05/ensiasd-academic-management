"use client"

import { DashboardHeader } from "@/components/dashboard-header"
import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { AlertTriangle, Info, CheckCircle, XCircle, Check } from "lucide-react"
import { mockNotifications, type Notification } from "@/lib/data"
import { useState } from "react"

export default function ProfessorNotificationsPage() {
  const [notifications, setNotifications] = useState(mockNotifications)

  const markAllRead = () => {
    setNotifications(notifications.map((n) => ({ ...n, read: true })))
  }

  const getIcon = (type: Notification["type"]) => {
    const icons = {
      info: Info,
      warning: AlertTriangle,
      error: XCircle,
      success: CheckCircle,
    }
    return icons[type]
  }

  const getIconStyle = (type: Notification["type"]) => {
    const styles = {
      info: "text-blue-500 bg-blue-50",
      warning: "text-amber-500 bg-amber-50",
      error: "text-red-500 bg-red-50",
      success: "text-emerald-500 bg-emerald-50",
    }
    return styles[type]
  }

  const unreadCount = notifications.filter((n) => !n.read).length

  return (
    <div className="min-h-screen">
      <DashboardHeader title="Notifications" subtitle="Stay informed of changes and updates" />

      <div className="p-6 space-y-6">
        {/* Header Actions */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Badge variant="secondary">{unreadCount} non lues</Badge>
          </div>
          <Button variant="outline" className="gap-2 bg-transparent" onClick={markAllRead}>
            <Check className="w-4 h-4" />
            Tout marquer comme lu
          </Button>
        </div>

        {/* Notifications List */}
        <Card>
          <CardContent className="p-0 divide-y">
            {notifications.map((notification) => {
              const Icon = getIcon(notification.type)
              return (
                <div
                  key={notification.id}
                  className={`flex items-start gap-4 p-4 transition-colors ${notification.read ? "bg-muted/30" : "bg-card hover:bg-muted/20"}`}
                >
                  <div className={`p-2 rounded-lg ${getIconStyle(notification.type)}`}>
                    <Icon className="w-5 h-5" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      <p className="font-medium">{notification.title}</p>
                      {!notification.read && <span className="w-2 h-2 rounded-full bg-primary" />}
                    </div>
                    <p className="text-sm text-muted-foreground">{notification.message}</p>
                    <p className="text-xs text-muted-foreground mt-2">
                      {new Date(notification.timestamp).toLocaleDateString("fr-FR", {
                        day: "numeric",
                        month: "long",
                        year: "numeric",
                        hour: "2-digit",
                        minute: "2-digit",
                      })}
                    </p>
                  </div>
                </div>
              )
            })}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
