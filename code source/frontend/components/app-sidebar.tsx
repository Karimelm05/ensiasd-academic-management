"use client"

import Link from "next/link"
import { usePathname, useRouter } from "next/navigation"
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarTrigger,
  useSidebar,
} from "@/components/ui/sidebar"
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar"
import {
  LayoutDashboard,
  Users,
  Calendar,
  BookOpen,
  Building2,
  FileText,
  Settings,
  Bell,
  LogOut,
  Clock,
  GraduationCap,
  ClipboardList,
  FileBarChart,
  ChevronRight,
  UserCog,
  CalendarCheck,
  UserCheck,
  Layers,
} from "lucide-react"
import { cn } from "@/lib/utils"
import { adminLogout } from "@/lib/api"

interface AppSidebarProps {
  role: "admin" | "professor" | "student"
  userName: string
  userEmail: string
}

const adminMenuItems = [
  { icon: LayoutDashboard, label: "Dashboard", href: "/admin" },
  { icon: CalendarCheck, label: "Academic Sessions", href: "/admin/academic-sessions" },
  { icon: Calendar, label: "Timetables", href: "/admin/schedules" },
  { icon: BookOpen, label: "Modules", href: "/admin/modules" },
  { icon: Layers, label: "Elements", href: "/admin/elements" },
  { icon: GraduationCap, label: "Majors", href: "/admin/majors" },
  { icon: UserCog, label: "Professor Types", href: "/admin/professor-types" },
  { icon: Users, label: "Manage Professors", href: "/admin/professors" },
  { icon: UserCheck, label: "Manage Students", href: "/admin/students" },
  { icon: Clock, label: "Workload", href: "/admin/workload" },
  { icon: FileBarChart, label: "Reports", href: "/admin/reports" },
  { icon: ClipboardList, label: "System Logs", href: "/admin/logs" },
  { icon: Settings, label: "Settings", href: "/admin/settings" },
]

const professorMenuItems = [
  { icon: LayoutDashboard, label: "Dashboard", href: "/professor" },
  { icon: Calendar, label: "My Schedule", href: "/professor/schedule" },
  { icon: BookOpen, label: "My Modules", href: "/professor/modules" },
  { icon: Clock, label: "Workload", href: "/professor/workload" },
  { icon: FileText, label: "Reports", href: "/professor/reports" },
]

const studentMenuItems = [
  { icon: LayoutDashboard, label: "Dashboard", href: "/student" },
  { icon: Calendar, label: "My Schedule", href: "/student/schedule" },
  { icon: GraduationCap, label: "My Courses", href: "/student/courses" },
  { icon: FileText, label: "Reports", href: "/student/reports" },
]

export function AppSidebar({ role, userName, userEmail }: AppSidebarProps) {
  const pathname = usePathname()
  const router = useRouter()
  const { state } = useSidebar()
  const collapsed = state === "collapsed"

  const menuItems = role === "admin" ? adminMenuItems : role === "professor" ? professorMenuItems : studentMenuItems

  const roleLabel = role === "admin" ? "Administrator" : role === "professor" ? "Professor" : "Student"

  return (
    <>
      <Sidebar className="border-r border-sidebar-border/50">
        <SidebarHeader className="p-4 border-b border-sidebar-border/50">
          <div className="flex items-center justify-between">
            <Link href={`/${role}`} className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-xl bg-primary flex items-center justify-center shadow-lg shadow-primary/20">
                <GraduationCap className="w-5 h-5 text-primary-foreground" />
              </div>
              {!collapsed && (
                <div className="flex flex-col">
                  <span className="font-bold text-base tracking-tight">TimetableApp</span>
                </div>
              )}
            </Link>
            {!collapsed && (
              <SidebarTrigger className="text-muted-foreground hover:text-foreground" />
            )}
          </div>
        </SidebarHeader>

      <SidebarContent className="px-2 py-4 scrollbar-thin">
        <SidebarMenu className="space-y-1">
          {menuItems.map((item) => {
            const isActive = pathname === item.href
            return (
              <SidebarMenuItem key={item.href + item.label}>
                <Link href={item.href} className="block">
                  <SidebarMenuButton
                    isActive={isActive}
                    className={cn(
                      "w-full h-10 px-3 rounded-lg transition-all duration-200",
                      isActive
                        ? "bg-primary text-primary-foreground shadow-md shadow-primary/20 font-medium"
                        : "text-muted-foreground hover:text-foreground hover:bg-muted/70"
                    )}
                  >
                    <item.icon className={cn(
                      "w-5 h-5 shrink-0",
                      isActive ? "text-blue-600" : ""
                    )} />
                    {!collapsed && (
                      <>
                        <span className="flex-1 text-left">{item.label}</span>
                        {isActive && <ChevronRight className="w-4 h-4 opacity-70" />}
                      </>
                    )}
                  </SidebarMenuButton>
                </Link>
              </SidebarMenuItem>
            )
          })}
        </SidebarMenu>
      </SidebarContent>
    </Sidebar>
    
    {/* Floating trigger button when sidebar is collapsed */}
    {collapsed && (
      <div className="p-4 mr-2">
        <SidebarTrigger className="text-muted-foreground hover:text-foreground bg-background border border-border rounded-md shadow-lg" />
      </div>
    )}
  </>
  )
}
