"use client"

import { useEffect, useState } from "react"
import { SidebarProvider, SidebarInset } from "@/components/ui/sidebar"
import { AppSidebar } from "@/components/app-sidebar"
import { useRouter } from "next/navigation"

export default function StudentLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter()
  const [student, setStudent] = useState<{ name: string; email: string } | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const storedStudent = localStorage.getItem("student")
    if (!storedStudent) {
      router.push("/")
      return
    }

    try {
      const parsedStudent = JSON.parse(storedStudent)
      setStudent({
        name: parsedStudent.name || "Student",
        email: parsedStudent.email || "student@university.edu"
      })
    } catch (e) {
      console.error("Failed to parse student data", e)
      router.push("/")
    } finally {
      setLoading(false)
    }
  }, [router])

  if (loading) {
    return <div className="min-h-screen flex items-center justify-center">Loading...</div>
  }

  if (!student) return null

  return (
    <SidebarProvider defaultOpen={true}>
      <div className="min-h-screen flex w-full bg-muted/30">
        <AppSidebar role="student" userName={student.name} userEmail={student.email} />
        <SidebarInset className="min-w-0 flex-1">
          <div className="flex-1">{children}</div>
        </SidebarInset>
      </div>
    </SidebarProvider>
  )
}
