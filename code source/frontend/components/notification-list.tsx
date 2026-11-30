"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { AlertTriangle, CheckCircle, Info, XCircle } from "lucide-react"
import type { Notification } from "@/lib/data"

interface NotificationListProps {
  notifications: Notification[]
  compact?: boolean
}

export function NotificationList({ notifications, compact = false }: NotificationListProps) {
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

  return (
    <Card>
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="text-base">Notifications</CardTitle>
          <Badge variant="secondary">{notifications.filter((n) => !n.read).length} nouvelles</Badge>
        </div>
      </CardHeader>
      <CardContent className="space-y-3">
        {notifications.slice(0, compact ? 3 : undefined).map((notification) => {
          const Icon = getIcon(notification.type)
          return (
            <div
              key={notification.id}
              className={`flex items-start gap-3 p-3 rounded-lg border transition-colors ${notification.read ? "bg-muted/30" : "bg-card"}`}
            >
              <div className={`p-2 rounded-lg ${getIconStyle(notification.type)}`}>
                <Icon className="w-4 h-4" />
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <p className="text-sm font-medium">{notification.title}</p>
                  {!notification.read && <span className="w-2 h-2 rounded-full bg-primary" />}
                </div>
                <p className="text-xs text-muted-foreground mt-0.5">{notification.message}</p>
                <p className="text-xs text-muted-foreground mt-1">
                  {new Date(notification.timestamp).toLocaleDateString("fr-FR", {
                    day: "numeric",
                    month: "short",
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
  )
}
