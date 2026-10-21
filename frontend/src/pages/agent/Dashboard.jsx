import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../../api/client'
import { fr } from '../../i18n/fr'

const t = fr.dashboard

const number = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 1 })

/** Tableau de bord du responsable : 4 indicateurs, catégories, délais par quartier, urgences. */
export default function Dashboard() {
  const [period, setPeriod] = useState('30')
  const [stats, setStats] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    setError(null)
    api.dashboard(period).then(setStats).catch(setError)
  }, [period])

  const maxReceived = Math.max(1, ...(stats?.by_category || []).map((c) => c.received))

  return (
    <>
      <div className="agent-toolbar">
        <h1>{t.title(t.periods[period])}</h1>
        <label className="visually-hidden" htmlFor="d-period">
          {t.period}
        </label>
        <select id="d-period" className="select" value={period} onChange={(e) => setPeriod(e.target.value)}>
          {Object.entries(t.periods).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </select>
      </div>

      {error && (
        <p className="alert alert-error" role="alert">
          {error.message}
        </p>
      )}

      {stats && (
        <>
          {/* Indicateurs : des chiffres, pas des graphiques */}
          <section className="stat-grid" aria-label={t.kpis}>
            <Stat label={t.received} value={number.format(stats.received)} />
            <Stat
              label={t.resolutionRate}
              value={stats.resolution_rate === null ? '—' : `${stats.resolution_rate} %`}
              tone="good"
              hint={t.resolvedCount(stats.resolved)}
            />
            <Stat
              label={t.avgDelay}
              value={stats.avg_resolution_days === null ? '—' : `${number.format(stats.avg_resolution_days)} j`}
            />
            <Stat
              label={t.overdue}
              value={number.format(stats.overdue)}
              tone={stats.overdue > 0 ? 'bad' : undefined}
              hint={t.openCount(stats.open)}
            />
          </section>

          <div className="dash-grid">
            {/* Par catégorie : une seule série → une seule couleur, valeur écrite à côté de chaque barre */}
            <section className="card dash-card" aria-labelledby="by-category">
              <h2 id="by-category" className="field-label">
                {t.byCategory}
              </h2>
              <ul className="bars">
                {stats.by_category.map((c) => (
                  <li key={c.key} title={t.categoryTooltip(c.label, c.received, c.resolved)}>
                    <div className="bar-label">
                      <span>{c.label}</span>
                      <strong>{c.received}</strong>
                    </div>
                    <div className="bar-track" aria-hidden="true">
                      <div className="bar-fill" style={{ width: `${(100 * c.received) / maxReceived}%` }} />
                    </div>
                    <span className="row-sub">{t.resolvedOf(c.resolved, c.received)}</span>
                  </li>
                ))}
              </ul>
            </section>

            <section className="card dash-card" aria-labelledby="by-neighborhood">
              <h2 id="by-neighborhood" className="field-label">
                {t.delayByNeighborhood}
              </h2>
              {stats.delay_by_neighborhood.length === 0 ? (
                <p className="muted">{t.noResolved}</p>
              ) : (
                <table className="dash-table">
                  <thead>
                    <tr>
                      <th scope="col">{t.neighborhood}</th>
                      <th scope="col">{t.resolvedShort}</th>
                      <th scope="col">{t.avgDelayShort}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {stats.delay_by_neighborhood.map((row) => (
                      <tr key={row.name}>
                        <td>{row.name}</td>
                        <td>{row.resolved}</td>
                        <td className={row.over_sla ? 'over-sla' : ''}>
                          {row.over_sla && <span aria-hidden="true">⏱ </span>}
                          {number.format(row.avg_days)} j
                          {row.over_sla && <span className="visually-hidden"> ({t.overSla})</span>}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
              {stats.delay_by_neighborhood.some((r) => r.over_sla) && <p className="row-sub">⏱ {t.overSla}</p>}
            </section>

            <section className="card dash-card" aria-labelledby="urgent">
              <h2 id="urgent" className="field-label">
                {t.urgent}
              </h2>
              {stats.urgent.length === 0 ? (
                <p className="muted">{t.noUrgent}</p>
              ) : (
                <ul className="urgent-list">
                  {stats.urgent.map((u) => (
                    <li key={u.id}>
                      {u.priority === 'high' ? (
                        <span className="badge badge-pending">{fr.priority.high}</span>
                      ) : (
                        <span className="badge badge-progress">⏱ {t.late}</span>
                      )}
                      <Link to={`/mairie?dossier=${u.id}`}>{u.title}</Link>
                      <span className="row-sub">
                        {u.is_overdue ? t.daysOpen(Math.floor(u.days_open)) : fr.myReports.confirmations(u.confirmations_count)}
                      </span>
                    </li>
                  ))}
                </ul>
              )}
            </section>
          </div>
        </>
      )}
    </>
  )
}

function Stat({ label, value, tone, hint }) {
  return (
    <div className="card stat">
      <p className="field-label" style={{ margin: 0 }}>
        {label}
      </p>
      <p className={`stat-value ${tone ? `stat-${tone}` : ''}`}>{value}</p>
      {hint && <p className="row-sub" style={{ margin: 0 }}>{hint}</p>}
    </div>
  )
}
