// Contexte d'authentification : expose l'utilisateur connecté à toute l'application.
// Les jetons sont gérés par api/client.js (renouvellement automatique).

import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { getSession, onSessionChange, setSession } from '../api/client'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [session, setLocalSession] = useState(getSession)

  useEffect(() => onSessionChange(setLocalSession), [])

  /** À appeler avec la réponse de /auth/login ou /auth/verify-phone. */
  const signIn = useCallback(({ access, refresh, user }) => setSession({ access, refresh, user }), [])
  const signOut = useCallback(() => setSession(null), [])

  const value = useMemo(() => ({ user: session?.user ?? null, signIn, signOut }), [session, signIn, signOut])
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  return useContext(AuthContext)
}
