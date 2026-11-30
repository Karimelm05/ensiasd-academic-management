"use client"

import type React from "react"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { GraduationCap, Shield, BookOpen, Users, Eye, EyeOff, Loader2, AlertCircle } from "lucide-react"
import { useRouter } from "next/navigation"
import { authLogin, ApiError } from "@/lib/api"
import { clearSession, storeSession } from "@/lib/session"
import { useToast } from "@/hooks/use-toast"

export default function LoginPage() {
  const router = useRouter()
  const { toast } = useToast()
  const [selectedRole, setSelectedRole] = useState<"admin" | "professor" | "student" | null>(null)
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [showPassword, setShowPassword] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!selectedRole || !email || !password) {
      toast({
        title: "Error",
        description: "Please fill in all fields and select a role",
        variant: "destructive",
      })
      return
    }

    setError(null)
    setIsLoading(true)
    
    try {
      const response = await authLogin({ email, password, role: selectedRole })

      if (!response.token) {
        throw new ApiError("Login response has no token", 500)
      }

      // Drop any previous session first, so no stale admin/professor/student entry survives
      clearSession()

      // Store the token and the user info only once the role is validated
      if (response.role === "admin" && response.admin) {
        if (!storeSession(response.token, "admin", response.admin)) {
          throw new ApiError("Cannot store the session: browser storage is blocked", 500)
        }
        toast({
          title: "Login successful",
          description: `Welcome ${response.admin.name || email}`,
        })
        router.push("/admin")
      } else if (response.role === "professor" && response.professor) {
        if (!storeSession(response.token, "professor", response.professor)) {
          throw new ApiError("Cannot store the session: browser storage is blocked", 500)
        }
        toast({
          title: "Connexion réussie",
          description: `Welcome ${response.professor.name || email}`,
        })
        router.push("/professor")
      } else if (response.role === "student" && response.student) {
        if (!storeSession(response.token, "student", response.student)) {
          throw new ApiError("Cannot store the session: browser storage is blocked", 500)
        }
        toast({
          title: "Connexion réussie",
          description: `Welcome ${response.student.name || email}`,
        })
        router.push("/student")
      } else {
        throw new ApiError("Invalid login response", 500)
      }
    } catch (err: any) {
      const message = err instanceof ApiError ? err.message : (err?.message || "Login failed. Check your credentials.")
      setError(message)
      toast({
        title: "Login error",
        description: message,
        variant: "destructive",
      })
    } finally {
      setIsLoading(false)
    }
  }

  const roles = [
    { id: "admin", label: "Administrator", icon: Shield, description: "Complete system management" },
    { id: "professor", label: "Teacher", icon: BookOpen, description: "Timetable consultation" },
    { id: "student", label: "Student", icon: Users, description: "View my schedule" },
  ] as const

  return (
    <main className="min-h-screen bg-muted flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        {/* Logo */}
        <div className="flex flex-col items-center gap-4 text-center mb-6">
          <div className="inline-flex items-center justify-center size-12 rounded-xl bg-primary">
            <GraduationCap className="size-6 text-primary-foreground" strokeWidth={1.5} aria-hidden="true" />
          </div>
          <h1 className="text-xl font-semibold text-foreground">Intelligent timetable management</h1>
        </div>

        <Card className="animate-fade-in">
          <CardHeader className="text-center">
            <CardTitle className="text-2xl font-semibold">Welcome Back</CardTitle>
            <CardDescription className="text-muted-foreground">Sign in to continue to your dashboard.</CardDescription>
          </CardHeader>
          <CardContent>
            {/* Role Selection */}
            <div className="grid grid-cols-3 gap-2 mb-6">
              {roles.map((role) => (
                <button
                  key={role.id}
                  type="button"
                  onClick={() => setSelectedRole(role.id)}
                  aria-pressed={selectedRole === role.id}
                  className={`flex flex-col items-center gap-2 px-2 py-3 rounded-lg border text-center transition-colors group outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 ${
                    selectedRole === role.id
                      ? "border-primary bg-primary/5 ring-1 ring-primary"
                      : "border-border hover:bg-muted"
                  }`}
                >
                  <role.icon
                    className={`size-5 ${selectedRole === role.id ? "text-primary" : "text-muted-foreground"}`}
                    strokeWidth={1.5}
                    aria-hidden="true"
                  />
                  <span className={`text-xs font-medium ${
                    selectedRole === role.id
                      ? "text-foreground"
                      : "text-muted-foreground group-hover:text-foreground"
                  }`}>
                    {role.label}
                  </span>
                </button>
              ))}
            </div>

            <form onSubmit={handleLogin} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="email" className="text-sm font-medium">Email or Username</Label>
                <Input
                  id="email"
                  type="email"
                  placeholder="you@example.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="h-11"
                />
              </div>

              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <Label htmlFor="password" className="text-sm font-medium">Password</Label>
                  <a href="#" className="text-sm text-primary font-medium rounded-sm outline-none hover:underline focus-visible:ring-2 focus-visible:ring-ring">
                    Forgot Password?
                  </a>
                </div>
                <div className="relative">
                  <Input
                    id="password"
                    type={showPassword ? "text" : "password"}
                    placeholder="••••••••"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    className="h-11 pr-12"
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    aria-label="Show password"
                    aria-pressed={showPassword}
                    className="absolute right-1 top-1/2 -translate-y-1/2 inline-flex size-9 items-center justify-center rounded-md text-muted-foreground transition-colors outline-none hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring"
                  >
                    {showPassword ? <EyeOff className="size-4" strokeWidth={1.5} /> : <Eye className="size-4" strokeWidth={1.5} />}
                  </button>
                </div>
              </div>

              {error && (
                <div role="alert" className="flex items-center gap-2 text-red-700 text-sm bg-red-50 border border-red-200 p-3 rounded-lg">
                  <AlertCircle className="size-4 shrink-0" strokeWidth={1.5} aria-hidden="true" />
                  <span>{error}</span>
                </div>
              )}

              <Button 
                type="submit" 
                className="w-full h-11 text-base font-medium" 
                disabled={!selectedRole || isLoading || !email || !password}
              >
                {isLoading ? (
                  <>
                    <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                    Signing in...
                  </>
                ) : (
                  "Sign In"
                )}
              </Button>
            </form>
          </CardContent>
        </Card>

        <p className="text-center text-sm text-muted-foreground mt-6">
          © 2024 University Name. All rights reserved.
        </p>
      </div>
    </main>
  )
}
