import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { api } from '../../api/client'
import { useAuth } from '../../auth/AuthContext'
import CitizenHeader from '../../components/CitizenHeader'
import Field from '../../components/Field'
import { fr } from '../../i18n/fr'

const t = fr.auth

// Comptes créés par « python manage.py seed » : boutons de remplissage rapide, en local seulement.
const DEV_ACCOUNTS = [
  { label: 'Citoyenne (Awa)', phone: '770000011' },
  { label: 'Agent propreté (Moussa)', phone: '770000002' },
]

export default function Login() {
  const { signIn } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [form, setForm] = useState({ phone: '', password: '' })
  const [error, setError] = useState(null)
  const [pending, setPending] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setPending(true)
    setError(null)
    try {
      const session = await api.login(form)
      const { user } = session
      if (!user.phone_verified) {
        // Compte jamais vérifié : on renvoie un code avant de continuer.
        const { demo_mode } = await api.resendCode(user.phone)
        navigate('/verification', { state: { phone: user.phone, demoMode: demo_mode, from: location.state?.from } })
        return
      }
      signIn(session)
      const home = user.role === 'citizen' ? '/mes-signalements' : '/mairie'
      navigate(location.state?.from || home, { replace: true })
    } catch (err) {
      setError(err.message)
      setPending(false)
    }
  }

  return (
    <>
      <CitizenHeader right={null} />
      <form className="page" style={{ paddingTop: 8 }} onSubmit={handleSubmit} noValidate>
        <div>
          <h1 className="page-title">{t.loginTitle}</h1>
          <p className="muted" style={{ marginBottom: 0 }}>
            {t.loginIntro}
          </p>
        </div>

        <Field
          label={t.phone}
          placeholder={t.phonePlaceholder}
          type="tel"
          inputMode="tel"
          autoComplete="tel-national"
          value={form.phone}
          onChange={(event) => setForm({ ...form, phone: event.target.value })}
        />
        <Field
          label={t.password}
          type="password"
          autoComplete="current-password"
          value={form.password}
          onChange={(event) => setForm({ ...form, password: event.target.value })}
        />

        {error && (
          <p className="alert alert-error" role="alert">
            {error}
          </p>
        )}

        {import.meta.env.DEV && (
          <div className="card" style={{ display: 'grid', gap: 8, padding: 16 }}>
            <p className="field-label" style={{ margin: 0 }}>
              {t.devAccounts}
            </p>
            {DEV_ACCOUNTS.map((account) => (
              <button
                key={account.phone}
                type="button"
                className="btn btn-soft"
                onClick={() => setForm({ phone: account.phone, password: 'jokko2026' })}
              >
                {account.label}
              </button>
            ))}
          </div>
        )}

        <div className="page-bottom">
          <button
            type="submit"
            className="btn btn-primary btn-block"
            disabled={pending || !form.phone || !form.password}
          >
            {pending ? t.loading : t.loginSubmit}
          </button>
          <Link to="/inscription" state={location.state} className="link-button" style={{ textAlign: 'center' }}>
            {t.noAccount}
          </Link>
        </div>
      </form>
    </>
  )
}
