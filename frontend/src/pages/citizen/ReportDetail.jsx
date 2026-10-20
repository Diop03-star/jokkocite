import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api } from '../../api/client'
import { StatusBadge } from '../../components/Badges'
import ProgressSteps from '../../components/ProgressSteps'
import { fr } from '../../i18n/fr'
import { formatRelativeDate } from '../../utils/format'

/**
 * Dossier d'un signalement : photo, description, historique.
 * Phase 4 : avant / après côte à côte, « Confirmer : c'est réglé » et « Toujours là ».
 */
export default function ReportDetail() {
  const { id } = useParams()
  const [report, setReport] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    api.report(id).then(setReport).catch(setError)
  }, [id])

  return (
    <div className="page">
      <Link to="/mes-signalements" className="link-button">
        ← {fr.nav.myReports}
      </Link>

      {error && (
        <p className="alert alert-error" role="alert">
          {error.message}
        </p>
      )}

      {report && (
        <>
          <div className="report-card-head">
            <h1 className="page-title" style={{ fontSize: '1.5rem' }}>
              {report.title}
            </h1>
            <StatusBadge status={report.status} labels={fr.citizenStatus} />
          </div>
          <p className="muted" style={{ margin: 0, fontWeight: 700 }}>
            {[report.category.short_label, report.neighborhood, report.landmark].filter(Boolean).join(' · ')}
          </p>
          <ProgressSteps status={report.status} />
          {report.proof_photo ? (
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
              {[
                ['Avant', report.photo, 'Photo envoyée avec le signalement'],
                ['Après', report.proof_photo, "Photo de preuve de l'intervention"],
              ].map(([label, src, alt]) => (
                <figure key={label} style={{ margin: 0 }}>
                  <img src={src} alt={alt} style={{ width: '100%', aspectRatio: '1', objectFit: 'cover', borderRadius: 'var(--radius-sm)' }} />
                  <figcaption className="field-label" style={{ marginTop: 4 }}>
                    {label}
                  </figcaption>
                </figure>
              ))}
            </div>
          ) : (
            <img
              src={report.photo}
              alt="Photo envoyée avec le signalement"
              style={{ width: '100%', borderRadius: 'var(--radius)', maxHeight: 320, objectFit: 'cover' }}
            />
          )}
          <p style={{ margin: 0 }}>{report.description}</p>

          <section className="card" aria-labelledby="history-title">
            <h2 id="history-title" style={{ fontSize: '1.1rem', marginBottom: 12 }}>
              Historique
            </h2>
            <ol style={{ margin: 0, paddingLeft: 20, display: 'grid', gap: 10 }}>
              {report.events.map((event) => (
                <li key={event.id}>
                  <strong>{event.to_status ? fr.citizenStatus[event.to_status] : event.type_label}</strong>
                  <span className="muted"> · {formatRelativeDate(event.created_at)}</span>
                  {event.comment && <p style={{ margin: '4px 0 0' }}>{event.comment}</p>}
                </li>
              ))}
            </ol>
          </section>
        </>
      )}
    </div>
  )
}
