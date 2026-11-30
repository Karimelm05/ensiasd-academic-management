"use client"

import React from "react"

import { SidebarProvider, SidebarInset } from "@/components/ui/sidebar"
import { AppSidebar } from "@/components/app-sidebar"

export default function ProfessorLayout({ children }: { children: React.ReactNode }) {
  const [user, setUser] = React.useState<{ name: string, email: string } | null>(null)

  React.useEffect(() => {
    try {
      const professorStr = localStorage.getItem("professor")
      if (professorStr) {
        const p = JSON.parse(professorStr)
        setUser({ name: p.name, email: p.email })
      }
    } catch (e) {
      console.error(e)
    }
  }, [])

  return (
    <SidebarProvider defaultOpen={true}>
      <div className="min-h-screen flex w-full bg-muted/30">
        <AppSidebar
          role="professor"
          userName={user?.name || "Enseignant"}
          userEmail={user?.email || "professor@university.edu"}
        />
        <SidebarInset className="min-w-0 flex-1">
          <div className="flex-1">{children}</div>
        </SidebarInset>
      </div>
    </SidebarProvider>
  )
}
