"use client"

import { Bell, Search, Moon, Sun, Menu } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar"
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger, DropdownMenuSeparator, DropdownMenuLabel } from "@/components/ui/dropdown-menu"
import { useState, useEffect } from "react"
import { useSidebar } from "@/components/ui/sidebar"
import { cn } from "@/lib/utils"
import { adminLogout } from "@/lib/api"
import { useRouter } from "next/navigation"

interface DashboardHeaderProps {
  title: string
  subtitle?: string
  notificationCount?: number
  userName?: string
  userRole?: string
}

export function DashboardHeader({
  title,
  subtitle,
  notificationCount = 0,
  userName = "Dr. Eleanor Vance",
  userRole = "Administrator"
}: DashboardHeaderProps) {
  const [isDark, setIsDark] = useState(false)
  const [mounted, setMounted] = useState(false)
  const { toggleSidebar } = useSidebar()

  const router = useRouter()
  const [user, setUser] = useState<{ name: string, role: string } | null>(null)

  useEffect(() => {
    setMounted(true)
    // Try to get user from localStorage
    try {
      const adminStr = localStorage.getItem("admin")
      const professorStr = localStorage.getItem("professor")
      const studentStr = localStorage.getItem("student")

      if (adminStr) {
        const u = JSON.parse(adminStr)
        setUser({ name: u.name, role: u.email || "Administrator" })
      } else if (professorStr) {
        const u = JSON.parse(professorStr)
        setUser({ name: u.name, role: u.email || "Professor" })
      } else if (studentStr) {
        const u = JSON.parse(studentStr)
        setUser({ name: u.name, role: u.email || "Student" })
      }
    } catch (e) {
      console.error("Failed to parse user from local storage", e)
    }
  }, [])

  // Use state user if available, otherwise fall back to props
  const displayName = user?.name || userName
  const displayRole = user?.role || userRole

  return (
    <header className="sticky top-0 z-30 bg-background/80 backdrop-blur-xl border-b border-border/40">
      <div className="flex items-center justify-between h-16 px-4 lg:px-6">
        {/* Left side - Mobile menu & Search */}
        <div className="flex items-center gap-4 flex-1">
          <Button
            variant="ghost"
            size="icon"
            className="md:hidden text-muted-foreground"
            onClick={toggleSidebar}
          >
            <Menu className="w-5 h-5" />
          </Button>

          <div className="relative hidden sm:block flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
            <Input
              placeholder="Search..."
              className="pl-10 h-10 bg-muted/40 border-border/50 focus:bg-background focus:border-primary/50 transition-all w-full rounded-xl"
            />
          </div>
        </div>

        {/* Right side - Actions */}
        <div className="flex items-center gap-2 lg:gap-3">
          {/* Mobile Search */}
          <Button variant="ghost" size="icon" className="sm:hidden text-muted-foreground">
            <Search className="w-5 h-5" />
          </Button>

          {/* Theme Toggle */}
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setIsDark(!isDark)}
            className="text-muted-foreground hover:text-foreground hover:bg-muted/70 rounded-xl hidden lg:flex"
          >
            {isDark ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
          </Button>

          {/* User Profile */}
          {mounted ? (
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <button className="flex items-center gap-3 pl-3 pr-1 py-1 rounded-xl hover:bg-muted/70 transition-colors">
                  <div className="hidden lg:block text-right">
                    <p className="text-sm font-semibold leading-none">{displayName}</p>
                    <p className="text-xs text-muted-foreground mt-0.5">{displayRole}</p>
                  </div>
                  <Avatar className="h-9 w-9 border-2 border-primary/20">
                    <AvatarImage src="/avatars/user.jpg" />
                    <AvatarFallback className="bg-primary/10 text-primary font-semibold text-sm">
                      {displayName.split(" ").map(n => n[0]).join("")}
                    </AvatarFallback>
                  </Avatar>
                </button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-56">
                <DropdownMenuLabel>My Account</DropdownMenuLabel>
                <DropdownMenuSeparator />
                <DropdownMenuItem>Profile</DropdownMenuItem>
                <DropdownMenuItem>Settings</DropdownMenuItem>
                <DropdownMenuSeparator />
                <DropdownMenuItem onClick={async () => {
                try {
                  // Best-effort call to backend logout for admins
                  if (user!.role === "admin") {
                    await adminLogout().catch(() => { })
                  }
                } finally {
                  if (typeof window !== "undefined") {
                    if (user!.role === "admin") localStorage.removeItem("admin")
                    if (user!.role === "professor") localStorage.removeItem("professor")
                    if (user!.role === "student") localStorage.removeItem("student")
                  }
                  router.push("/")
                }
              }} className="text-red-600">Log out</DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          ) : (
            <button className="flex items-center gap-3 pl-3 pr-1 py-1 rounded-xl hover:bg-muted/70 transition-colors">
              <div className="hidden lg:block text-right">
                <p className="text-sm font-semibold leading-none">{userName}</p>
                <p className="text-xs text-muted-foreground mt-0.5">{userRole}</p>
              </div>
              <Avatar className="h-9 w-9 border-2 border-primary/20">
                <AvatarImage src="/avatars/user.jpg" />
                <AvatarFallback className="bg-primary/10 text-primary font-semibold text-sm">
                  {userName.split(" ").map(n => n[0]).join("")}
                </AvatarFallback>
              </Avatar>
            </button>
          )}
        </div>
      </div>

      {/* Page Title - Below the main header */}
      <div className="px-4 lg:px-6 py-4 border-t border-border/30 bg-background/50">
        <h1 className="text-2xl font-bold text-foreground">{title}</h1>
        {subtitle && <p className="text-sm text-muted-foreground mt-1">{subtitle}</p>}
      </div>
    </header>
  )
}
