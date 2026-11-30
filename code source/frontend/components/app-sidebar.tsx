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
  { icon: CalendarCheck, label: "Academic Sessions", group: "Planning", href: "/admin/academic-sessions" },
  { icon: Calendar, label: "Timetables", group: "Planning", href: "/admin/schedules" },
  { icon: BookOpen, label: "Modules", group: "Planning", href: "/admin/modules" },
  { icon: Layers, label: "Elements", group: "Planning", href: "/admin/elements" },
  { icon: GraduationCap, label: "Majors", group: "Planning", href: "/admin/majors" },
  { icon: UserCog, label: "Professor Types", group: "People", href: "/admin/professor-types" },
  { icon: Users, label: "Manage Professors", group: "People", href: "/admin/professors" },
  { icon: UserCheck, label: "Manage Students", group: "People", href: "/admin/students" },
  { icon: Clock, label: "Workload", group: "People", href: "/admin/workload" },
  { icon: FileBarChart, label: "Reports", group: "System", href: "/admin/reports" },
  { icon: ClipboardList, label: "System Logs", group: "System", href: "/admin/logs" },
  { icon: Settings, label: "Settings", group: "System", href: "/admin/settings" },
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
  // Ungrouped items come first; only the admin menu defines groups.
  const sections = [undefined, "Planning", "People", "System"]
    .map((name) => ({ name, items: menuItems.filter((item) => ("group" in item ? item.group : undefined) === name) }))
    .filter((section) => section.items.length > 0)

  const roleLabel = role === "admin" ? "Administrator" : role === "professor" ? "Professor" : "Student"

  return (
    <>
      <Sidebar className="border-r border-sidebar-border">
        <SidebarHeader className="h-16 justify-center px-4 py-0 border-b border-sidebar-border">
          <div className="flex items-center justify-between">
            <Link href={`/${role}`} className="flex items-center gap-3 rounded-md outline-none focus-visible:ring-2 focus-visible:ring-sidebar-ring">
              <div className="size-8 rounded-lg bg-primary flex items-center justify-center">
                <GraduationCap className="size-5 text-primary-foreground" strokeWidth={1.5} aria-hidden="true" />
              </div>
              {!collapsed && (
                <div className="flex flex-col">
                  <span className="font-semibold text-base">TimetableApp</span>
                </div>
              )}
            </Link>
            {!collapsed && (
              <SidebarTrigger className="text-muted-foreground hover:text-foreground" />
            )}
          </div>
        </SidebarHeader>

      <SidebarContent className="px-2 py-3 scrollbar-thin">
        <nav aria-label="Main">
          {sections.map((section) => (
            <div key={section.name ?? "top"}>
              {section.name && !collapsed && (
                <p className="px-3 pt-4 pb-1 text-xs font-medium text-muted-foreground" aria-hidden="true">
                  {section.name}
                </p>
              )}
              <SidebarMenu className="gap-1" aria-label={section.name}>
                {section.items.map((item) => {
                  const isActive = pathname === item.href
                  return (
                    <SidebarMenuItem key={item.href + item.label}>
                      <SidebarMenuButton
                        asChild
                        isActive={isActive}
                        className={cn(
                          "h-9 gap-2.5 px-3 rounded-lg transition-colors",
                          "text-muted-foreground hover:text-foreground hover:bg-muted",
                          "data-[active=true]:bg-muted data-[active=true]:text-foreground data-[active=true]:ring-1 data-[active=true]:ring-inset data-[active=true]:ring-sidebar-border"
                        )}
                      >
                        <Link href={item.href} aria-current={isActive ? "page" : undefined}>
                          <item.icon className={cn("size-4", isActive && "text-primary")} strokeWidth={1.5} aria-hidden="true" />
                          {!collapsed && <span>{item.label}</span>}
                        </Link>
                      </SidebarMenuButton>
                    </SidebarMenuItem>
                  )
                })}
              </SidebarMenu>
            </div>
          ))}
        </nav>
      </SidebarContent>
    </Sidebar>
    
    {/* Floating trigger button when sidebar is collapsed */}
    {collapsed && (
      <div className="p-4 mr-2">
        <SidebarTrigger className="text-muted-foreground hover:text-foreground bg-background border border-border rounded-md" />
      </div>
    )}
  </>
  )
}
