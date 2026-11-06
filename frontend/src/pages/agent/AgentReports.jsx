import { useCallback, useEffect, useRef, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { api } from '../../api/client'
import { PriorityBadge, StatusBadge } from '../../components/Badges'
import { fr } from '../../i18n/fr'
import AgentReportPanel from './AgentReportPanel'

const t = fr.agent
const OPEN_STATUSES = 'new,assigned,in_progress'

export default function AgentReports() {
  const [searchParams, setSearchParams] = useSearchParams()
  const selectedId = searchParams.get('dossier')

  const [options, setOptions] = useState(null)
  const [filters, setFilters] = useState({ status: '', category: '', service: '', overdue: false, q: '' })
  const [query, setQuery] = useState('') // recherche saisie, appliquée après une courte pause
  const [reports, setReports] = useState(null)
  const [detail, setDetail] = useState(null)
  const [panelKey, setPanelKey] = useState(0)
  const [savedNotice, setSavedNotice] = useState(null)
  const [error, setError] = useState(null)
  const scrollToPanel = useRef(false)

  const select = useCallback(
    (id, { fromUser = false } = {}) => setSearchParams((params) => {
      scrollToPanel.current = fromUser
      params.set('dossier', id)
      return params
    }, { replace: true }),
    [setSearchParams],
  )

  useEffect(() => {
    api.agentOptions().then(setOptions).catch(setError)
  }, [])

  useEffect(() => {
    const timer = setTimeout(() => setFilters((f) => ({ ...f, q: query.trim() })), 300)
    return () => clearTimeout(timer)
  }, [query])

  const loadList = useCallback(() => {
    setError(null)
    return api
      .agentReports({ ...filters, overdue: filters.overdue ? 'true' : '' })
      .then(setReports)
      .catch(setError)
  }, [filters])

  useEffect(() => {
    loadList()
  }, [loadList])

  // Sans dossier choisi, on ouvre le plus prioritaire.
  useEffect(() => {
    if (!selectedId && reports?.length) select(reports[0].id)
  }, [reports, selectedId, select])

  useEffect(() => {
    if (!selectedId) return
    setSavedNotice(null)
    api.agentReport(selectedId).then(setDetail).catch(setError)
  }, [selectedId])

  // Écran étroit : le panneau est sous la liste, on le fait défiler à l'écran après un clic.
  useEffect(() => {
    if (!detail || !scrollToPanel.current) return
    scrollToPanel.current = false
    if (window.matchMedia('(max-width: 1100px)').matches) {
      document.getElementById('agent-panel')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    }
  }, [detail])

  function handleSaved(updated, message) {
    setDetail(updated)
    setSavedNotice(message)
    setPanelKey((k) => k + 1)
    loadList()
  }

  const setFilter = (name) => (event) =>
    setFilters({ ...filters, [name]: event.target.type === 'checkbox' ? event.target.checked : event.target.value })

  return (
    <>
      <div className="agent-toolbar">
        <h1>{fr.nav.agentReports}</h1>
        <label className="visually-hidden" htmlFor="f-status">{t.status}</label>
        <select id="f-status" className="select" value={filters.status} onChange={setFilter('status')}>
          <option value="">{t.allStatuses}</option>
          <option value={OPEN_STATUSES}>{t.openOnly}</option>
          {options?.statuses.map((s) => (
            <option key={s.value} value={s.value}>
              {s.label}
            </option>
          ))}
        </select>
        <label className="visually-hidden" htmlFor="f-category">{t.category}</label>
        <select id="f-category" className="select" value={filters.category} onChange={setFilter('category')}>
          <option value="">{t.allCategories}</option>
          {options?.categories.map((c) => (
            <option key={c.key} value={c.key}>
              {c.short_label}
            </option>
          ))}
        </select>
        <label className="visually-hidden" htmlFor="f-service">{t.assignTo}</label>
        <select id="f-service" className="select" value={filters.service} onChange={setFilter('service')}>
          <option value="">{t.allServices}</option>
          {options?.services.map((s) => (
            <option key={s.id} value={s.id}>
              {s.name}
            </option>
          ))}
        </select>
        <label className="visually-hidden" htmlFor="f-q">{t.search}</label>
        <input
          id="f-q"
          className="input"
          type="search"
          placeholder={t.searchPlaceholder}
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <label className="check">
          <input type="checkbox" checked={filters.overdue} onChange={setFilter('overdue')} />
          {t.overdueOnly}
        </label>
      </div>

      {error && (
        <p className="alert alert-error" role="alert" style={{ marginBottom: 16 }}>
          {error.message}{' '}
          <button type="button" className="link-button" onClick={loadList}>
            {t.retry}
          </button>
        </p>
      )}

      <div className="agent-grid">
        <div>
          <p className="row-sub" style={{ margin: '0 0 8px' }} aria-live="polite">
            {reports && t.count(reports.length)}
          </p>
          <div className="table-card">
            <table className="data-table">
              <thead>
                <tr>
                  <th scope="col">{t.columns.priority}</th>
                  <th scope="col">{t.columns.report}</th>
                  <th scope="col">{t.columns.confirmations}</th>
                  <th scope="col">{t.columns.status}</th>
                </tr>
              </thead>
              <tbody>
                {reports?.map((report) => (
                  <tr
                    key={report.id}
                    aria-selected={String(report.id) === selectedId}
                    onClick={() => select(report.id, { fromUser: true })}
                  >
                    <td>
                      <PriorityBadge priority={report.priority} />
                    </td>
                    <td>
                      {/* Vrai bouton pour le clavier ; la ligne entière reste cliquable à la souris */}
                      <button type="button" className="row-title" onClick={() => select(report.id, { fromUser: true })}>
                        {report.title}
                      </button>
                      <div className="row-sub">
                        {[report.category.short_label, report.neighborhood].filter(Boolean).join(' · ')}
                        {report.is_overdue && <span className="overdue"> · ⏱ {t.overdue}</span>}
                        {report.citizen_claim && <span> · {t.citizenClaim}</span>}
                        {report.resolved_by_citizen && report.status === 'resolved' && <span> · {t.resolvedByCitizen}</span>}
                      </div>
                    </td>
                    <td>{report.confirmations_count}</td>
                    <td>
                      <StatusBadge status={report.status} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {reports?.length === 0 && (
              <p className="muted" style={{ padding: 20, margin: 0 }}>
                {t.empty}
              </p>
            )}
          </div>
        </div>

        {detail && options ? (
          <AgentReportPanel
            key={`${detail.id}-${panelKey}`}
            report={detail}
            options={options}
            onSaved={handleSaved}
            initialNotice={savedNotice}
          />
        ) : (
          <p className="muted">{t.selectHint}</p>
        )}
      </div>
    </>
  )
}
