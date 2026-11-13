"use client"

import { useState, useEffect, useCallback } from "react"
import { DashboardHeader } from "@/components/dashboard-header"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Search, Download, RefreshCw, AlertTriangle, Info, XCircle, Loader2 } from "lucide-react"
import axiosInstance from "@/lib/axios"

interface LogEntry {
  id: string
  type: "info" | "warning" | "error"
  action: string
  details: string
  user: string
  timestamp: string
}

export default function LogsPage() {
  const [logs, setLogs] = useState<LogEntry[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [filterType, setFilterType] = useState("all")
  const [searchQuery, setSearchQuery] = useState("")

  const parseLogs = (rawLogs: string[]): LogEntry[] => {
    return rawLogs
      .map((line, index) => {
        // Trim the line first to remove any leading/trailing whitespace
        const trimmedLine = line.trim()
        if (!trimmedLine) return null
        
        // Improved regex to handle spaces around pipes and levels
        // Format: 2025-12-21 22:11:05.270 | SUCCESS  | app:success:12 - Response: GET /api/v1/admin/dashboard - Status: 200 - Duration: 0.0045s
        const regex = /^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3})\s*\|\s*(\w+)\s*\|\s*(.*?)\s+-\s+(.*)$/
        const match = trimmedLine.match(regex)

        if (match) {
          const [, timestamp, level, source, message] = match
          
          const trimmedLevel = level.trim().toUpperCase()
          let type: "info" | "warning" | "error" = "info"
          if (trimmedLevel === "WARNING") type = "warning"
          if (["ERROR", "CRITICAL"].includes(trimmedLevel)) type = "error"

          // Split message into action and details for cleaner display
          let action = message.trim()
          let details = message.trim()
          
          // Try to extract meaningful action from common patterns
          if (message.startsWith("Request:") || message.startsWith("Response:")) {
            // For request/response logs, show the first part as action
            const firstPart = message.split(" - ")[0]
            action = firstPart
            details = message
          } else {
            // For other logs, use the full message as both action and details
            action = message.length > 50 ? message.substring(0, 50) + "..." : message
            details = message
          }

          return {
            id: `log-${index}`,
            type,
            action: action || "System Action",
            details: details || message,
            user: source,
            timestamp: timestamp.replace(" ", "T"),
          }
        }

        // Fallback for non-standard logs - but log it for debugging
        console.warn("Failed to parse log line:", trimmedLine)
        return {
          id: `log-${index}`,
          type: "info" as const,
          action: "System Log",
          details: trimmedLine,
          user: "System",
          timestamp: new Date().toISOString(),
        }
      })
      .filter(log => log !== null) // Remove null entries
      .reverse() // Show newest first
  }

  const fetchLogs = useCallback(async () => {
    setIsLoading(true)
    try {
      const response = await axiosInstance.get("/admin/logs")
      if (response.data && response.data.logs) {
        const parsedLogs = parseLogs(response.data.logs)
        console.log("Total logs received:", response.data.logs.length)
        console.log("Total logs parsed:", parsedLogs.length)
        console.log("Logs by type:", {
          info: parsedLogs.filter(l => l.type === "info").length,
          warning: parsedLogs.filter(l => l.type === "warning").length,
          error: parsedLogs.filter(l => l.type === "error").length
        })
        setLogs(parsedLogs)
      }
    } catch (error) {
      console.error("Failed to fetch logs:", error)
    } finally {
      setIsLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchLogs()
    
  }, [fetchLogs])

  const filteredLogs = logs.filter((log) => {
    const matchesType = filterType === "all" || log.type.toLowerCase() === filterType.toLocaleLowerCase()
    const matchesSearch =
      log.action.toLowerCase().includes(searchQuery.toLowerCase()) ||
      log.details.toLowerCase().includes(searchQuery.toLowerCase()) ||
      log.user.toLowerCase().includes(searchQuery.toLowerCase())
    return matchesType && matchesSearch
  })

  const getLogIcon = (type: LogEntry["type"]) => {
    const icons = {
      info: Info,
      warning: AlertTriangle,
      error: XCircle,
    }
    return icons[type]
  }

  const getLogStyle = (type: LogEntry["type"]) => {
    const styles = {
      info: "text-blue-500 bg-blue-50",
      warning: "text-amber-500 bg-amber-50",
      error: "text-red-500 bg-red-50",
    }
    return styles[type]
  }

  const exportLogs = () => {
    const content = logs.map(l => `${l.timestamp} | ${l.type.toUpperCase()} | ${l.details}`).join('\n')
    const blob = new Blob([content], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `system-logs-${new Date().toISOString().split('T')[0]}.txt`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  }


  return (
    <div className="min-h-screen">
      <DashboardHeader title="Journaux Système" subtitle="Historique des actions et événements système" />

      <div className="p-6 space-y-6">
        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Card>
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-blue-50 text-blue-500">
                <Info className="w-5 h-5" />
              </div>
              <div>
                <p className="text-2xl font-bold">{logs.filter((l) => l.type === "info").length}</p>
                <p className="text-sm text-muted-foreground">Informations</p>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-amber-50 text-amber-500">
                <AlertTriangle className="w-5 h-5" />
              </div>
              <div>
                <p className="text-2xl font-bold">{logs.filter((l) => l.type === "warning").length}</p>
                <p className="text-sm text-muted-foreground">Avertissements</p>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4 flex items-center gap-4">
              <div className="p-3 rounded-xl bg-red-50 text-red-500">
                <XCircle className="w-5 h-5" />
              </div>
              <div>
                <p className="text-2xl font-bold">{logs.filter((l) => l.type === "error").length}</p>
                <p className="text-sm text-muted-foreground">Erreurs</p>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Filters */}
        <div className="flex flex-col sm:flex-row gap-4 items-start sm:items-center justify-between">
          <div className="flex gap-2 flex-wrap">
            <div className="relative w-64">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
              <Input
                placeholder="Rechercher dans les logs..."
                className="pl-9"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
            </div>
            <Select value={filterType} onValueChange={setFilterType}>
              <SelectTrigger className="w-40">
                <SelectValue placeholder="Type" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">Tous les types</SelectItem>
                <SelectItem value="info">Information</SelectItem>
                <SelectItem value="warning">Avertissement</SelectItem>
                <SelectItem value="error">Erreur</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <div className="flex gap-2">
            <Button 
              variant="outline" 
              className="gap-2 bg-transparent"
              onClick={fetchLogs}
              disabled={isLoading}
            >
              {isLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <RefreshCw className="w-4 h-4" />}
              Actualiser
            </Button>
            <Button 
              variant="outline" 
              className="gap-2 bg-transparent"
              onClick={exportLogs}
              disabled={logs.length === 0}
            >
              <Download className="w-4 h-4" />
              Exporter
            </Button>
          </div>
        </div>

        {/* Logs List */}
        <Card>
          <CardHeader>
            <CardTitle>Historique</CardTitle>
          </CardHeader>
          <CardContent>
            {isLoading ? (
              <div className="flex flex-col items-center justify-center py-12 text-muted-foreground">
                <Loader2 className="w-8 h-8 animate-spin mb-4" />
                <p>Chargement des journaux...</p>
              </div>
            ) : filteredLogs.length === 0 ? (
              <div className="text-center py-12 text-muted-foreground">
                Aucun journal trouvé.
              </div>
            ) : (
              <div className="space-y-2">
                {filteredLogs.map((log) => {
                  const Icon = getLogIcon(log.type)
                  return (
                    <div
                      key={log.id}
                      className="flex items-start gap-4 p-4 rounded-lg border hover:bg-muted/30 transition-colors"
                    >
                      <div className={`p-2 rounded-lg ${getLogStyle(log.type)}`}>
                        <Icon className="w-4 h-4" />
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 mb-1">
                          <span className="font-medium">{log.action}</span>
                          <Badge variant="outline" className="text-xs">
                            {log.type === "info" ? "Info" : log.type === "warning" ? "Attention" : "Erreur"}
                          </Badge>
                        </div>
                        <p className="text-sm text-muted-foreground font-mono break-all">{log.details}</p>
                        <div className="flex items-center gap-4 mt-2 text-xs text-muted-foreground">
                          <span>Source: {log.user}</span>
                          <span>
                            {new Date(log.timestamp).toLocaleString("fr-FR", {
                              day: "numeric",
                              month: "short",
                              year: "numeric",
                              hour: "2-digit",
                              minute: "2-digit",
                              second: "2-digit"
                            })}
                          </span>
                        </div>
                      </div>
                    </div>
                  )
                })}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
