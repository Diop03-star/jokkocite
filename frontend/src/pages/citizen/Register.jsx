import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { api, fieldErrors } from '../../api/client'
import CitizenHeader from '../../components/CitizenHeader'
import Field from '../../components/Field'
import { fr } from '../../i18n/fr'

const t = fr.auth

export default function Register() {
  const navigate = useNavigate()
  const location = useLocation()
  const [form, setForm] = useState({ full_name: '', phone: '', password: '' })
  const [errors, setErrors] = useState({})
  const [pending, setPending] = useState(false)

  const update = (field) => (event) => setForm({ ...form, [field]: event.target.value })

  async function handleSubmit(event) {
    event.preventDefault()
    setPending(true)
    setErrors({})
    try {
      const { phone, demo_mode } = await api.register(form)
      navigate('/verification', { state: { phone, demoMode: demo_mode, from: location.state?.from } })
    } catch (error) {
      setErrors({ ...fieldErrors(error), general: error.message })
      setPending(false)
    }
  }

  return (
    <>
      <CitizenHeader right={null} />
      <form className="page" style={{ paddingTop: 8 }} onSubmit={handleSubmit} noValidate>
        <div>
          <h1 className="page-title">{t.registerTitle}</h1>
          <p className="muted" style={{ marginBottom: 0 }}>
            {t.registerIntro}
          </p>
        </div>

        <Field
          label={t.fullName}
          placeholder={t.fullNamePlaceholder}
          autoComplete="name"
          required
          value={form.full_name}
          onChange={update('full_name')}
          error={errors.full_name}
        />
        <Field
          label={t.phone}
          placeholder={t.phonePlaceholder}
          type="tel"
          inputMode="tel"
          autoComplete="tel-national"
          required
          value={form.phone}
          onChange={update('phone')}
          error={errors.phone}
        />
        <Field
          label={t.password}
          placeholder={t.passwordPlaceholder}
          type="password"
          autoComplete="new-password"
          minLength={6}
          required
          value={form.password}
          onChange={update('password')}
          error={errors.password}
        />
        <p className="info-box">{t.smsInfo}</p>

        {errors.general && !errors.full_name && !errors.phone && !errors.password && (
          <p className="alert alert-error" role="alert">
            {errors.general}
          </p>
        )}

        <div className="page-bottom">
          <button type="submit" className="btn btn-primary btn-block" disabled={pending}>
            {pending ? t.loading : t.registerSubmit}
          </button>
          <Link to="/connexion" state={location.state} className="link-button" style={{ textAlign: 'center' }}>
            {t.haveAccount}
          </Link>
        </div>
      </form>
    </>
  )
}
