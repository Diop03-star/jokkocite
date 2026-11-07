import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { api } from '../../api/client'
import { useAuth } from '../../auth/AuthContext'
import { homeFor } from '../../auth/redirect'
import CitizenHeader from '../../components/CitizenHeader'
import Field from '../../components/Field'
import { CheckIcon } from '../../components/Icons'
import { fr } from '../../i18n/fr'
import { clearFollow, readFollow } from '../../utils/follow'
import { formatPhone } from '../../utils/format'

const t = fr.follow

/**
 * Compte habitant = un numéro de téléphone + un code SMS, sans nom ni mot de passe.
 * Sert à « Suivre mon dossier » après un signalement sans compte, et à se reconnecter.
 */
export default function Follow() {
  const { signIn } = useAuth()
  const navigate = useNavigate()
  const { state } = useLocation()
  const follow = state?.follow ?? readFollow()

  const [step, setStep] = useState('phone') // phone → code
  const [fullName, setFullName] = useState('')
  const [phone, setPhone] = useState('')
  const [sentTo, setSentTo] = useState(null) // { phone, demo_mode }
  const [code, setCode] = useState('')
  const [error, setError] = useState(null)
  const [pending, setPending] = useState(false)

  async function sendCode(event) {
    event.preventDefault()
    setPending(true)
    setError(null)
    try {
      setSentTo(await api.phoneStart(phone, fullName.trim()))
      setCode('')
      setStep('code')
    } catch (err) {
      setError(err.message)
    }
    setPending(false)
  }

  async function verify(event) {
    event.preventDefault()
    setPending(true)
    setError(null)
    let session
    try {
      session = await api.verifyPhone({ phone: sentTo.phone, code, full_name: fullName.trim() })
    } catch (err) {
      setError(err.message)
      setPending(false)
      return
    }
    signIn(session)
    if (session.user.role !== 'citizen') {
      navigate(homeFor(session.user), { replace: true })
      return
    }
    let followed = null
    if (follow) {
      try {
        followed = await api.followReport(follow.id, follow.token)
      } catch {
        /* jeton expiré ou déjà rattaché : le compte est créé quand même */
      }
      clearFollow()
    }
    navigate('/mes-signalements', { replace: true, state: followed ? { followed } : null })
  }

  if (step === 'code') {
    return (
      <>
        <CitizenHeader right={null} />
        <form className="page" style={{ paddingTop: 8 }} onSubmit={verify} noValidate>
          <div>
            <h1 className="page-title">{t.codeTitle}</h1>
            <p className="muted" style={{ marginBottom: 0 }}>
              {t.codeIntro(formatPhone(sentTo.phone))}{' '}
              <button type="button" className="link-button" onClick={() => setStep('phone')}>
                {t.changeNumber}
              </button>
            </p>
          </div>
          <Field
            label={fr.auth.code}
            inputMode="numeric"
            autoComplete="one-time-code"
            maxLength={6}
            placeholder="••••••"
            autoFocus
            value={code}
            onChange={(event) => setCode(event.target.value.replace(/\D/g, ''))}
            error={error}
            style={{ fontSize: '1.5rem', letterSpacing: '0.4em' }}
          />
          {sentTo.demo_mode && <p className="info-box">{fr.auth.demoHint}</p>}
          <div className="page-bottom">
            <button type="submit" className="btn btn-primary btn-block" disabled={pending || code.length !== 6}>
              {pending ? fr.auth.loading : t.validate}
            </button>
            <button type="button" className="link-button" onClick={sendCode}>
              {fr.auth.resend}
            </button>
          </div>
        </form>
      </>
    )
  }

  return (
    <>
      <CitizenHeader right={null} />
      <form className="page" style={{ paddingTop: 8 }} onSubmit={sendCode} noValidate>
        <div>
          <h1 className="page-title">{follow ? t.title : t.loginTitle}</h1>
          <p className="muted" style={{ marginBottom: 0 }}>
            {t.intro}
          </p>
        </div>
        <Field
          label={fr.auth.fullName}
          autoComplete="name"
          placeholder={fr.auth.fullNamePlaceholder}
          maxLength={150}
          autoFocus
          value={fullName}
          onChange={(event) => setFullName(event.target.value)}
        />
        <Field
          label={t.phone}
          type="tel"
          inputMode="tel"
          autoComplete="tel"
          placeholder={fr.auth.phonePlaceholder}
          value={phone}
          onChange={(event) => setPhone(event.target.value)}
          error={error}
        />
        <ul className="benefits">
          {t.benefits.map((benefit) => (
            <li key={benefit}>
              <CheckIcon size={20} /> {benefit}
            </li>
          ))}
        </ul>
        <div className="page-bottom">
          <button type="submit" className="btn btn-primary btn-block" disabled={pending || fullName.trim().length < 2 || phone.replace(/\D/g, '').length < 9}>
            {pending ? fr.auth.loading : t.sendCode}
          </button>
          <Link to="/" className="link-button" style={{ textAlign: 'center' }}>
            {t.notNow}
          </Link>
        </div>
      </form>
    </>
  )
}
