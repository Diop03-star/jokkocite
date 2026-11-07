import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from './AuthContext'

/**
 * Protège un groupe de routes.
 * roles : rôles autorisés (ex. ['agent', 'admin']). Sans rôles, il suffit d'être connecté.
 * Un numéro non vérifié est renvoyé vers la saisie du code SMS.
 */
export default function ProtectedRoute({ roles }) {
  const { user } = useAuth()
  const location = useLocation()

  if (!user) {
    // Habitants : numéro + code SMS. Mairie : téléphone + mot de passe.
    return <Navigate to={roles ? '/connexion' : '/suivi'} replace state={{ from: location.pathname }} />
  }
  if (!user.phone_verified) {
    return <Navigate to="/verification" replace state={{ phone: user.phone, from: location.pathname }} />
  }
  if (roles && !roles.includes(user.role)) {
    return <Navigate to="/" replace />
  }
  return <Outlet />
}
