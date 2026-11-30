import { Card, CardContent } from "@/components/ui/card"
import { cn } from "@/lib/utils"
import type { LucideIcon } from "lucide-react"
import { TrendingUp, TrendingDown } from "lucide-react"

interface StatCardProps {
  title: string
  value: string | number
  subtitle?: string
  icon: LucideIcon
  trend?: {
    value: number
    label: string
  }
  variant?: "default" | "primary" | "success" | "warning" | "danger"
  className?: string
}

export function StatCard({ title, value, subtitle, icon: Icon, trend, variant = "default", className }: StatCardProps) {
  // Only warning and danger colour the icon: there the colour carries meaning.
  const iconStyles = {
    default: "text-muted-foreground",
    primary: "text-muted-foreground",
    success: "text-muted-foreground",
    warning: "text-foreground",
    danger: "text-red-700",
  }

  return (
    <Card className={cn("gap-0 py-0", className)}>
      <CardContent className="flex flex-col gap-2 p-5">
        <div className="flex items-center justify-between gap-2">
          <p className="text-sm text-muted-foreground">{title}</p>
          <Icon className={cn("size-4 shrink-0", iconStyles[variant])} strokeWidth={1.5} aria-hidden="true" />
        </div>
        <div className="flex items-baseline gap-2">
          <p className="text-3xl font-semibold leading-none tabular-nums">{value}</p>
          {trend && (
            <span className={cn(
              "inline-flex items-center gap-1 text-xs font-medium tabular-nums",
              trend.value >= 0 ? "text-emerald-700" : "text-red-700"
            )}>
              {trend.value >= 0 ? (
                <TrendingUp className="size-3" aria-hidden="true" />
              ) : (
                <TrendingDown className="size-3" aria-hidden="true" />
              )}
              {trend.value >= 0 ? "+" : ""}{trend.value}%
            </span>
          )}
        </div>
        {subtitle && (
          <p className={cn(
            "text-sm",
            trend ? (trend.value >= 0 ? "text-emerald-700" : "text-red-700") : "text-muted-foreground"
          )}>
            {trend && (trend.value >= 0 ? "↑ " : "↓ ")}{subtitle}
          </p>
        )}
      </CardContent>
    </Card>
  )
}
