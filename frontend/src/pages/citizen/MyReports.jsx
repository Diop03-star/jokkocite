import { useEffect, useMemo, useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { api } from '../../api/client'
import { useAuth } from '../../auth/AuthContext'
import { useLogout } from '../../auth/useLogout'
import { StatusBadge } from '../../components/Badges'
import ProgressSteps from '../../components/ProgressSteps'
import { fr } from '../../i18n/fr'
import { formatPhone, formatRelativeDate } from '../../utils/format'

const t = fr.myReports

const TABS = {
  all: () => true,
  open: (r) => r.status !== 'resolved',
  resolved: (r) => r.status === 'resolved',
}

// Date de la dernière visite, pour repérer les dossiers mis à jour depuis.
function lastSeenKey(user) {
  return `jokkocite.lastSeen.${user.id}`
}
function readLastSeen(user) {
  try {
    return localStorage.getItem(lastSeenKey(user))
  } catch {
    return null
  }
}
function writeLastSeen(user) {
  try {
    localStorage.setItem(lastSeenKey(user), new Date().toISOString())
  } catch {
    /* sans stockage, pas de badge « mise à jour » */
  }
}

export default function MyReports() {
  const { user } = useAuth()
  const logout = useLogout()
  const location = useLocation()
  const navigate = useNavigate()
  const [reports, setReports] = useState(null)
  const [error, setError] = useState(null)
  const [tab, setTab] = useState('all')
  const [lastSeen] = useState(() => readLastSeen(user))
  const [created] = useState(() => location.state?.created ?? null)
  const [followed] = useState(() => location.state?.followed ?? null)

  function load() {
    setError(null)
    api.myReports().then(setReports).catch(setError)
  }

  useEffect(() => {
    load()
    // Le message « signalement envoyé » ne doit pas réapparaître si on recharge la page.
    if (location.state?.created || location.state?.followed) navigate(location.pathname, { replace: true, state: null })
    return () => writeLastSeen(user)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const isUpdated = (report) =>
    Boolean(lastSeen && report.status !== 'new' && new Date(report.updated_at) > new Date(lastSeen))
  const updatesCount = useMemo(() => (reports || []).filter(isUpdated).length, [reports]) // eslint-disable-line react-hooks/exhaustive-deps
  const visible = (reports || []).filter(TABS[tab])

  return (
    <div className="page">
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 12 }}>
        <div>
          <p className="field-label" style={{ margin: 0 }}>
            {t.hello}
          </p>
          <h1 className="page-title">{user.first_name || formatPhone(user.phone)}</h1>
        </div>
        {updatesCount > 0 && <span className="badge badge-progress">{t.updates(updatesCount)}</span>}
      </header>

      {created && (
        <p className="alert alert-success" role="status">
          {fr.newReport.success(created.service || 'service concerné')}
        </p>
      )}
      {followed && (
        <p className="alert alert-success" role="status">
          {fr.follow.followed}
        </p>
      )}

      <div className="chips" role="group" aria-label="Filtrer mes signalements">
        {Object.entries(t.tabs).map(([key, label]) => (
          <button key={key} type="button" className="chip" aria-pressed={tab === key} onClick={() => setTab(key)}>
            {key === 'all' && reports ? `${label} · ${reports.length}` : label}
          </button>
        ))}
      </div>

      {error && (
        <div className="alert alert-error" role="alert">
          {error.message}{' '}
          <button type="button" className="link-button" onClick={load}>
            {t.retry}
          </button>
        </div>
      )}

      {reports && visible.length === 0 && <p className="muted">{reports.length ? t.emptyTab : t.empty}</p>}

      <ul style={{ listStyle: 'none', margin: 0, padding: 0, display: 'grid', gap: 14 }}>
        {visible.map((report) => (
          <li key={report.id}>
            <article className={`card report-card ${isUpdated(report) ? 'updated' : ''}`}>
              <div className="report-card-head">
                <h2>{report.title}</h2>
                <StatusBadge status={report.status} labels={fr.citizenStatus} />
              </div>
              <p className="muted" style={{ margin: 0, fontWeight: 700, fontSize: '0.9rem' }}>
                {[report.category.short_label, report.neighborhood, formatRelativeDate(report.created_at)]
                  .filter(Boolean)
                  .join(' · ')}
              </p>

              {report.status === 'resolved' ? (
                <Link to={`/signalements/${report.id}`} className="link-button">
                  {t.beforeAfter}
                </Link>
              ) : (
                <>
                  <ProgressSteps status={report.status} />
                  <p style={{ margin: 0, fontSize: '0.95rem' }}>
                    {[
                      report.status !== 'new' && report.service && t.team(report.service.replace(/^Service /, '')),
                      report.confirmations_count > 0 && t.confirmations(report.confirmations_count),
                    ]
                      .filter(Boolean)
                      .join(' · ')}
                  </p>
                  <Link to={`/signalements/${report.id}`} className="link-button" style={{ minHeight: 0 }}>
                    {t.details}
                  </Link>
                </>
              )}
            </article>
          </li>
        ))}
      </ul>

      <div className="page-bottom">
        <Link to="/signaler" className="btn btn-primary btn-block">
          {t.newReport}
        </Link>
        <button
          type="button"
          className="link-button"
          onClick={logout}
        >
          {fr.nav.logout}
        </button>
      </div>
    </div>
  )
}
