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
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50/50 to-indigo-100/50 flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        {/* Logo */}
        <div className="text-center mb-8 animate-fade-in">
          <div className="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-primary shadow-lg shadow-primary/25 mb-4">
            <GraduationCap className="w-8 h-8 text-primary-foreground" />
          </div>
          <h1 className="text-xl font-bold text-foreground">Intelligent timetable management</h1>
        </div>

        <Card className="shadow-xl shadow-slate-200/50 border-0 backdrop-blur-sm bg-white/80 animate-fade-in">
          <CardHeader className="text-center pb-2 pt-8">
            <CardTitle className="text-2xl font-bold">Welcome Back</CardTitle>
            <CardDescription className="text-muted-foreground">Sign in to continue to your dashboard.</CardDescription>
          </CardHeader>
          <CardContent className="p-6 pt-4">
            {/* Role Selection */}
            <div className="grid grid-cols-3 gap-3 mb-6">
              {roles.map((role) => (
                <button
                  key={role.id}
                  type="button"
                  onClick={() => setSelectedRole(role.id)}
                  className={`p-4 rounded-xl border-2 transition-all duration-200 text-center group ${
                    selectedRole === role.id 
                      ? "border-primary bg-primary/5 shadow-md shadow-primary/10" 
                      : "border-border/50 hover:border-primary/30 hover:bg-muted/50"
                  }`}
                >
                  <div className={`w-10 h-10 mx-auto mb-2 rounded-xl flex items-center justify-center transition-all ${
                    selectedRole === role.id 
                      ? "bg-primary text-primary-foreground" 
                      : "bg-muted text-muted-foreground group-hover:bg-primary/10 group-hover:text-primary"
                  }`}>
                    <role.icon className="w-5 h-5" />
                  </div>
                  <span className={`text-xs font-medium transition-colors ${
                    selectedRole === role.id 
                      ? "text-primary" 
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
                  className="h-11 bg-muted/30 border-border/50 focus:border-primary focus:ring-primary/20 transition-all"
                />
              </div>

              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <Label htmlFor="password" className="text-sm font-medium">Password</Label>
                  <a href="#" className="text-sm text-primary hover:text-primary/80 transition-colors font-medium">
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
                    className="h-11 bg-muted/30 border-border/50 focus:border-primary focus:ring-primary/20 transition-all pr-10"
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground transition-colors"
                  >
                    {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
              </div>

              {error && (
                <div className="flex items-center gap-2 text-red-600 text-sm bg-red-50 border border-red-100 p-3 rounded-md">
                  <AlertCircle className="w-4 h-4" />
                  <span>{error}</span>
                </div>
              )}

              <Button 
                type="submit" 
                className="w-full h-11 text-base font-medium shadow-lg shadow-primary/25 hover:shadow-xl hover:shadow-primary/30 transition-all duration-200" 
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

        <p className="text-center text-sm text-muted-foreground mt-8">
          © 2024 University Name. All rights reserved.
        </p>
      </div>
    </div>
  )
}
