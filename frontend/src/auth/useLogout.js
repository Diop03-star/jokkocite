import { useNavigate } from 'react-router-dom'
import { useAuth } from './AuthContext'

/**
 * Déconnexion vers la carte publique.
 * La session est effacée juste après la navigation : sinon la page protégée
 * qu'on quitte redirigerait d'abord vers « Me connecter ».
 */
export function useLogout() {
  const { signOut } = useAuth()
  const navigate = useNavigate()
  return () => {
    navigate('/', { replace: true })
    setTimeout(signOut, 0)
  }
}
