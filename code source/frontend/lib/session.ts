// Token storage and 401 handling shared by lib/api.ts and lib/axios.ts
const STORED_KEYS = ["token", "admin", "professor", "student"]

export function getToken(): string | null {
  if (typeof window === "undefined") return null
  try {
    return localStorage.getItem("token")
  } catch {
    return null // storage blocked (private mode, disabled): behave as logged out
  }
}

export function authHeaders(): Record<string, string> {
  const token = getToken()
  return token ? { Authorization: `Bearer ${token}` } : {}
}

export function clearSession(): void {
  if (typeof window === "undefined") return
  STORED_KEYS.forEach((key) => {
    try {
      localStorage.removeItem(key)
    } catch {
      // storage blocked: nothing to clear
    }
  })
}

/** Store the token and the user object of the logged-in role. Returns false if storage is blocked. */
export function storeSession(token: string, userKey: "admin" | "professor" | "student", user: unknown): boolean {
  if (typeof window === "undefined") return false
  try {
    localStorage.setItem("token", token)
    localStorage.setItem(userKey, JSON.stringify(user))
    return true
  } catch {
    clearSession() // do not leave a token without its user
    return false
  }
}

/** On a 401 from the API: drop the stored session and go back to the login page. */
export function handleUnauthorized(): void {
  if (typeof window === "undefined") return
  clearSession()
  if (window.location.pathname !== "/") window.location.href = "/"
}
