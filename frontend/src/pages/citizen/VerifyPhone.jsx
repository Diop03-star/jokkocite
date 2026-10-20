import { useState } from 'react'
import { Navigate, useLocation, useNavigate } from 'react-router-dom'
import { api } from '../../api/client'
import { useAuth } from '../../auth/AuthContext'
import { homeFor } from '../../auth/redirect'
import CitizenHeader from '../../components/CitizenHeader'
import Field from '../../components/Field'
import { fr } from '../../i18n/fr'
import { formatPhone } from '../../utils/format'

const t = fr.auth

export default function VerifyPhone() {
  const { signIn } = useAuth()
  const navigate = useNavigate()
  const { state } = useLocation()
  const [code, setCode] = useState('')
  const [error, setError] = useState(null)
  const [notice, setNotice] = useState(null)
  const [pending, setPending] = useState(false)

  if (!state?.phone) return <Navigate to="/inscription" replace />

  async function handleSubmit(event) {
    event.preventDefault()
    setPending(true)
    setError(null)
    try {
      const session = await api.verifyPhone({ phone: state.phone, code })
      signIn(session)
      navigate(session.user.role === 'citizen' ? state.from || '/signaler' : homeFor(session.user), { replace: true })
    } catch (err) {
      setError(err.message)
      setPending(false)
    }
  }

  async function resend() {
    setError(null)
    try {
      await api.resendCode(state.phone)
      setNotice(t.resent)
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <>
      <CitizenHeader right={null} />
      <form className="page" style={{ paddingTop: 8 }} onSubmit={handleSubmit} noValidate>
        <div>
          <h1 className="page-title">{t.verifyTitle}</h1>
          <p className="muted" style={{ marginBottom: 0 }}>
            {t.verifyIntro(formatPhone(state.phone))}
          </p>
        </div>

        <Field
          label={t.code}
          inputMode="numeric"
          autoComplete="one-time-code"
          pattern="\d{6}"
          maxLength={6}
          placeholder="••••••"
          autoFocus
          value={code}
          onChange={(event) => setCode(event.target.value.replace(/\D/g, ''))}
          error={error}
          style={{ fontSize: '1.5rem', letterSpacing: '0.4em' }}
        />
        {state.demoMode !== false && <p className="info-box">{t.demoHint}</p>}
        {notice && (
          <p className="alert alert-success" role="status">
            {notice}
          </p>
        )}

        <div className="page-bottom">
          <button type="submit" className="btn btn-primary btn-block" disabled={pending || code.length !== 6}>
            {pending ? t.loading : t.verifySubmit}
          </button>
          <button type="button" className="link-button" onClick={resend}>
            {t.resend}
          </button>
        </div>
      </form>
    </>
  )
}
