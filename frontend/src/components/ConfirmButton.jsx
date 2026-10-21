import { useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { api } from '../api/client'
import { useAuth } from '../auth/AuthContext'
import { fr } from '../i18n/fr'

/**
 * « Je confirme · N » : soutenir un signalement existant au lieu d'en créer un doublon.
 * Un second appui retire la confirmation. Sans compte, on passe par la connexion.
 */
export default function ConfirmButton({ report, onChange, className = 'btn btn-outline' }) {
  const { user } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [pending, setPending] = useState(false)
  const [error, setError] = useState(null)

  async function toggle() {
    if (!user) {
      navigate('/connexion', { state: { from: location.pathname } })
      return
    }
    setPending(true)
    setError(null)
    try {
      const result = report.confirmed_by_me ? await api.unconfirm(report.id) : await api.confirm(report.id)
      onChange?.({ ...report, ...result })
    } catch (err) {
      setError(err.message)
    } finally {
      setPending(false)
    }
  }

  const label = report.confirmed_by_me
    ? fr.map.confirmed(report.confirmations_count)
    : fr.map.confirm(report.confirmations_count)

  return (
    <>
      <button type="button" className={className} onClick={toggle} disabled={pending} aria-pressed={!!report.confirmed_by_me}>
        {label}
      </button>
      {error && (
        <p className="field-error" role="alert" style={{ gridColumn: '1 / -1' }}>
          {error}
        </p>
      )}
    </>
  )
}
