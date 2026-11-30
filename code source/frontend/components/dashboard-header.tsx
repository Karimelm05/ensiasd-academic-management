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
import { clearSession } from "@/lib/session"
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
    <>
    <header className="sticky top-0 z-30 bg-background border-b border-border">
      <div className="flex items-center justify-between h-16 px-4 lg:px-6">
        {/* Left side - Mobile menu & Search */}
        <div className="flex items-center gap-4 flex-1">
          <Button
            variant="ghost"
            size="icon"
            className="md:hidden text-muted-foreground"
            onClick={toggleSidebar}
            aria-label="Menu"
          >
            <Menu className="w-5 h-5" />
          </Button>

          <div className="relative hidden sm:block flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 size-4 text-muted-foreground" strokeWidth={1.5} aria-hidden="true" />
            <Input
              placeholder="Search..."
              aria-label="Search"
              className="pl-9 h-9 w-full bg-muted/60"
            />
          </div>
        </div>

        {/* Right side - Actions */}
        <div className="flex items-center gap-2 lg:gap-3">
          {/* Mobile Search */}
          <Button variant="ghost" size="icon" className="sm:hidden text-muted-foreground" aria-label="Search">
            <Search className="w-5 h-5" />
          </Button>

          {/* Theme Toggle */}
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setIsDark(!isDark)}
            className="text-muted-foreground hover:text-foreground hover:bg-muted hidden lg:flex"
            aria-label="Toggle theme"
          >
            {isDark ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
          </Button>

          {/* User Profile */}
          {mounted ? (
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <button className="flex items-center gap-3 pl-3 pr-1 py-1 rounded-lg transition-colors outline-none hover:bg-muted focus-visible:ring-2 focus-visible:ring-ring">
                  <div className="hidden lg:block text-right">
                    <p className="text-sm font-medium leading-none">{displayName}</p>
                    <p className="text-xs text-muted-foreground mt-1">{displayRole}</p>
                  </div>
                  <Avatar className="size-9 border border-border">
                    <AvatarImage src="/avatars/user.jpg" />
                    <AvatarFallback className="bg-muted text-foreground font-medium text-sm">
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
                  clearSession() // never throws
                  router.push("/")
                }
              }} className="text-red-600">Log out</DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          ) : (
            <button className="flex items-center gap-3 pl-3 pr-1 py-1 rounded-lg transition-colors outline-none hover:bg-muted focus-visible:ring-2 focus-visible:ring-ring">
              <div className="hidden lg:block text-right">
                <p className="text-sm font-medium leading-none">{userName}</p>
                <p className="text-xs text-muted-foreground mt-1">{userRole}</p>
              </div>
              <Avatar className="size-9 border border-border">
                <AvatarImage src="/avatars/user.jpg" />
                <AvatarFallback className="bg-muted text-foreground font-medium text-sm">
                  {userName.split(" ").map(n => n[0]).join("")}
                </AvatarFallback>
              </Avatar>
            </button>
          )}
        </div>
      </div>

    </header>

      {/* Page title: scrolls with the page so only the toolbar stays fixed */}
      <div className="px-4 lg:px-6 pt-6">
        <h1 className="text-2xl font-semibold text-foreground">{title}</h1>
        {subtitle && <p className="text-sm text-muted-foreground mt-1">{subtitle}</p>}
      </div>
    </>
  )
}
