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
  const iconContainerStyles = {
    default: "bg-slate-100 text-slate-600",
    primary: "bg-primary/10 text-primary",
    success: "bg-emerald-50 text-emerald-600",
    warning: "bg-amber-50 text-amber-600",
    danger: "bg-red-50 text-red-600",
  }

  const trendStyles = {
    positive: "text-emerald-600 bg-emerald-50",
    negative: "text-red-600 bg-red-50",
  }

  return (
    <Card className={cn(
      "overflow-hidden border-border/50 shadow-sm hover:shadow-md transition-all duration-200 card-hover",
      className
    )}>
      <CardContent className="p-5">
        <div className="flex items-start justify-between">
          <div className="space-y-2 flex-1">
            <p className="text-sm font-medium text-muted-foreground">{title}</p>
            <div className="flex items-baseline gap-2">
              <p className="text-3xl font-bold tracking-tight">{value}</p>
              {trend && (
                <span className={cn(
                  "inline-flex items-center gap-0.5 text-xs font-medium px-1.5 py-0.5 rounded-md",
                  trend.value >= 0 ? trendStyles.positive : trendStyles.negative
                )}>
                  {trend.value >= 0 ? (
                    <TrendingUp className="w-3 h-3" />
                  ) : (
                    <TrendingDown className="w-3 h-3" />
                  )}
                  {trend.value >= 0 ? "+" : ""}{trend.value}%
                </span>
              )}
            </div>
            {subtitle && (
              <p className={cn(
                "text-sm",
                trend ? (trend.value >= 0 ? "text-emerald-600" : "text-red-600") : "text-muted-foreground"
              )}>
                {trend && (trend.value >= 0 ? "↑ " : "↓ ")}{subtitle}
              </p>
            )}
          </div>
          <div className={cn(
            "p-3 rounded-xl flex-shrink-0",
            iconContainerStyles[variant]
          )}>
            <Icon className="w-6 h-6" />
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
