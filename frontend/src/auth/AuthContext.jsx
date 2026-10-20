// Contexte d'authentification.
// Phase 1 : squelette seulement (utilisateur gardé dans le navigateur).
// Phase 2 : branchement sur /api/auth/login et les jetons JWT.

import { createContext, useCallback, useContext, useMemo, useState } from 'react'

const STORAGE_KEY = 'jokkocite.auth'
const AuthContext = createContext(null)

function readStored() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) || null
  } catch {
    return null
  }
}

export function AuthProvider({ children }) {
  const [auth, setAuth] = useState(readStored)

  const signIn = useCallback((value) => {
    setAuth(value)
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(value))
    } catch {
      /* stockage indisponible : la session reste en mémoire */
    }
  }, [])

  const signOut = useCallback(() => {
    setAuth(null)
    try {
      localStorage.removeItem(STORAGE_KEY)
    } catch {
      /* rien à faire */
    }
  }, [])

  const value = useMemo(
    () => ({ user: auth?.user ?? null, token: auth?.access ?? null, signIn, signOut }),
    [auth, signIn, signOut],
  )
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  return useContext(AuthContext)
}
