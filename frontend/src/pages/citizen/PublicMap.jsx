import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../../api/client'
import { useConfig } from '../../api/useConfig'
import { useAuth } from '../../auth/AuthContext'
import { PublicStatusBadge } from '../../components/Badges'
import CitizenHeader from '../../components/CitizenHeader'
import ConfirmButton from '../../components/ConfirmButton'
import { CameraIcon } from '../../components/Icons'
import BaseMap from '../../components/map/BaseMap'
import Legend from '../../components/map/Legend'
import StatusMarker from '../../components/map/StatusMarker'
import { fr } from '../../i18n/fr'
import { formatRelativeDate } from '../../utils/format'

/** Carte publique : tous les signalements, sans aucune donnée personnelle. */
export default function PublicMap() {
  const { user } = useAuth()
  const { config } = useConfig()
  const filters = [{ key: 'all', label: fr.categories.all }].concat(
    (config?.categories || []).map((c) => ({ key: c.key, label: c.short_label || c.label })),
  )
  const [filter, setFilter] = useState('all')
  const [reports, setReports] = useState(null)
  const [error, setError] = useState(null)
  const [selectedId, setSelectedId] = useState(null)

  useEffect(() => {
    // Chargé une fois (connecté ou non, pour savoir ce que j'ai déjà confirmé) ; le filtre est appliqué localement.
    api.publicReports().then(setReports).catch(setError)
  }, [user?.id])

  const visible = useMemo(
    () => (reports || []).filter((r) => filter === 'all' || r.category.key === filter),
    [reports, filter],
  )
  const points = useMemo(() => (reports || []).map((r) => [r.latitude, r.longitude]), [reports])
  const selected = visible.find((r) => r.id === selectedId) ?? null

  function updateReport(updated) {
    setReports((list) => list.map((r) => (r.id === updated.id ? { ...r, ...updated } : r)))
  }

  return (
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', background: 'var(--surface)', minHeight: '100dvh' }}>
      <CitizenHeader />
      <div className="chips" style={{ padding: '0 20px 16px' }} role="group" aria-label="Filtrer par catégorie">
        {filters.map(({ key, label }) => (
          <button key={key} type="button" className="chip" aria-pressed={filter === key} onClick={() => setFilter(key)}>
            {label}
          </button>
        ))}
      </div>

      <section className="map-wrap" aria-label="Carte des signalements">
        <BaseMap points={points}>
          {visible.map((report) => (
            <StatusMarker
              key={report.id}
              report={report}
              selected={report.id === selectedId}
              onSelect={(r) => setSelectedId(r.id)}
            />
          ))}
        </BaseMap>

        <div className="map-sheet map-sheet-docked" aria-live="polite">
          {!selected && <Legend />}
          {error && (
            <p className="alert alert-error" role="alert">
              {error.message}
            </p>
          )}
          {!reports && !error && <p className="card muted" style={{ margin: 0 }}>{fr.map.loading}</p>}
          {reports && visible.length === 0 && <p className="card muted" style={{ margin: 0 }}>{fr.map.empty}</p>}

          {selected && (
            <article className="card" style={{ display: 'grid', gap: 8 }} aria-label={selected.title}>
              <div className="report-card-head">
                <span className="eyebrow">{selected.category.short_label}</span>
                <PublicStatusBadge status={selected.status} />
              </div>
              <h2 style={{ fontSize: '1.25rem' }}>{selected.title}</h2>
              <p className="muted" style={{ margin: 0 }}>
                {[selected.neighborhood, fr.map.reportedAgo(formatRelativeDate(selected.created_at))].filter(Boolean).join(' · ')}
              </p>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10, marginTop: 4 }}>
                {selected.is_mine ? (
                  <span className="btn btn-soft" style={{ cursor: 'default' }}>
                    {fr.map.yourReport}
                  </span>
                ) : selected.status === 'resolved' ? (
                  <button type="button" className="btn btn-soft" onClick={() => setSelectedId(null)}>
                    {fr.map.close}
                  </button>
                ) : (
                  <ConfirmButton report={selected} onChange={updateReport} />
                )}
                <Link to={`/signalements/${selected.id}`} className="btn btn-soft">
                  {fr.map.seeReport}
                </Link>
              </div>
            </article>
          )}

          {/* Bouton principal en verre dépoli, posé sur la carte */}
          <div className="photo-dock">
            <Link to="/signaler" className="btn btn-primary btn-block btn-photo">
              <CameraIcon size={26} />
              {fr.nav.report}
            </Link>
            <p className="photo-dock-hint">{fr.nav.reportHint}</p>
          </div>
        </div>
      </section>
    </div>
  )
}
