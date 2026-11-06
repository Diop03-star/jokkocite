import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api } from '../../api/client'
import { useAuth } from '../../auth/AuthContext'
import { PublicStatusBadge } from '../../components/Badges'
import CitizenAction from '../../components/CitizenAction'
import ConfirmButton from '../../components/ConfirmButton'
import { fr } from '../../i18n/fr'

const t = fr.detail
const STEPS = ['new', 'assigned', 'in_progress', 'resolved']

function formatDate(iso) {
  return iso ? new Date(iso).toLocaleDateString('fr-FR', { day: 'numeric', month: 'short' }) : ''
}

/** Date de chaque étape, d'après l'historique (le passage le plus récent à cette étape). */
function stepDates(report) {
  const dates = { new: report.created_at }
  for (const event of report.events) {
    if (event.to_status && event.to_status !== 'new') dates[event.to_status] = event.created_at
  }
  if (report.resolved_at) dates.resolved = report.resolved_at
  return dates
}

/**
 * Dossier public (écran « Avant / Après ») : visible sans compte, aucune donnée personnelle.
 * L'auteur d'un dossier réglé répond « Confirmer : c'est réglé » ou « Toujours là ».
 */
export default function ReportDetail() {
  const { id } = useParams()
  const { user } = useAuth()
  const [report, setReport] = useState(null)
  const [error, setError] = useState(null)
  const [notice, setNotice] = useState(null)
  const [askReopen, setAskReopen] = useState(false)
  const [pending, setPending] = useState(false)

  useEffect(() => {
    api.publicReport(id).then(setReport).catch(setError)
  }, [id, user?.id])

  async function sendFeedback(resolved) {
    setPending(true)
    setError(null)
    try {
      const updated = await api.feedback(report.id, resolved)
      setReport(updated)
      setNotice(resolved ? t.thanks : t.reopened)
      setAskReopen(false)
    } catch (err) {
      setError(err)
    } finally {
      setPending(false)
    }
  }

  if (!report) {
    return (
      <div className="page">
        <Link to="/" className="link-button">
          {t.back}
        </Link>
        {error && (
          <p className="alert alert-error" role="alert">
            {error.message}
          </p>
        )}
      </div>
    )
  }

  const dates = stepDates(report)
  const current = STEPS.indexOf(report.status)
  const canGiveFeedback = report.is_mine && report.status === 'resolved' && !report.citizen_confirmed_resolution

  return (
    <div className="page">
      <div className="report-card-head" style={{ alignItems: 'center' }}>
        <Link to="/" className="link-button">
          {t.back}
        </Link>
        <PublicStatusBadge status={report.status} />
      </div>

      <div>
        <p className="eyebrow" style={{ margin: '0 0 4px' }}>
          {report.category.short_label} · {t.file(report.id)}
        </p>
        <h1 className="page-title" style={{ fontSize: '1.7rem' }}>
          {report.title}
        </h1>
        <p className="muted" style={{ margin: '6px 0 0', fontWeight: 700 }}>
          {[report.neighborhood, report.landmark].filter(Boolean).join(' · ')}
        </p>
      </div>

      {report.proof_photo ? (
        <div className="before-after">
          <figure>
            <img src={report.photo} alt={t.beforeAlt} />
            <figcaption className="tag tag-before">{t.before}</figcaption>
          </figure>
          <figure>
            <img src={report.proof_photo} alt={t.afterAlt} />
            <figcaption className="tag tag-after">{t.after}</figcaption>
          </figure>
        </div>
      ) : (
        <img
          src={report.photo}
          alt={t.beforeAlt}
          style={{ width: '100%', maxHeight: 340, objectFit: 'cover', borderRadius: 'var(--radius)' }}
        />
      )}

      <section className="card" aria-label="Avancement du dossier">
        <ol className="steps">
          {STEPS.map((step, index) => (
            <li key={step} className={index <= current ? 'done' : 'todo'}>
              <span className="dot" aria-hidden="true" />
              <span>
                {step === 'assigned' ? t.steps.assigned(report.service) : t.steps[step]}
                <span className="visually-hidden">{index <= current ? ' (fait)' : ' (à venir)'}</span>
              </span>
              <span className="muted" style={{ fontWeight: 500 }}>
                {index <= current ? formatDate(dates[step]) : ''}
              </span>
            </li>
          ))}
        </ol>
      </section>

      {report.resolved_by_citizen && report.status === 'resolved' && (
        <section className="card">
          <p className="alert alert-success" style={{ margin: report.citizen_note ? '0 0 10px' : 0 }}>
            {t.resolvedByCitizen}
          </p>
          {report.citizen_note && (
            <>
              <p className="field-label" style={{ margin: '0 0 6px' }}>
                {t.citizenNote}
              </p>
              <p style={{ margin: 0 }}>{report.citizen_note}</p>
            </>
          )}
        </section>
      )}

      {report.agent_note && (
        <section className="card">
          <p className="field-label" style={{ margin: '0 0 6px' }}>
            {t.agentNote}
          </p>
          <p style={{ margin: 0 }}>{report.agent_note}</p>
        </section>
      )}

      <section className="card">
        <p className="field-label" style={{ margin: '0 0 6px' }}>
          {t.description}
        </p>
        <p style={{ margin: 0 }}>{report.description}</p>
      </section>

      <CitizenAction report={report} onChange={setReport} />

      {notice && (
        <p className="alert alert-success" role="status">
          {notice}
        </p>
      )}
      {error && (
        <p className="alert alert-error" role="alert">
          {error.message}
        </p>
      )}

      <div className="page-bottom">
        {canGiveFeedback && !askReopen && (
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
            <button type="button" className="btn btn-primary" disabled={pending} onClick={() => sendFeedback(true)}>
              {t.confirmResolved}
            </button>
            <button type="button" className="btn btn-danger-outline" disabled={pending} onClick={() => setAskReopen(true)}>
              {t.stillThere}
            </button>
          </div>
        )}
        {askReopen && (
          <div className="card" style={{ display: 'grid', gap: 10 }}>
            <p style={{ margin: 0, fontWeight: 700 }}>{t.stillThereConfirm}</p>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
              <button type="button" className="btn btn-soft" onClick={() => setAskReopen(false)}>
                Annuler
              </button>
              <button type="button" className="btn btn-danger-outline" disabled={pending} onClick={() => sendFeedback(false)}>
                {t.stillThere}
              </button>
            </div>
          </div>
        )}
        {!report.is_mine && report.status !== 'resolved' && (
          <ConfirmButton report={report} onChange={(updated) => setReport(updated)} className="btn btn-outline btn-block" />
        )}
        {report.is_mine && (
          <Link to="/mes-signalements" className="link-button" style={{ textAlign: 'center' }}>
            ← {fr.nav.myReports}
          </Link>
        )}
      </div>
    </div>
  )
}
