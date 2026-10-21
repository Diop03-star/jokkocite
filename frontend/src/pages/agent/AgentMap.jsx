import { useCallback, useEffect, useMemo, useState } from 'react'
import { Circle, Tooltip, useMap } from 'react-leaflet'
import { Link } from 'react-router-dom'
import { api } from '../../api/client'
import { PriorityBadge, StatusBadge } from '../../components/Badges'
import BaseMap from '../../components/map/BaseMap'
import Legend from '../../components/map/Legend'
import StatusMarker from '../../components/map/StatusMarker'
import { fr } from '../../i18n/fr'

const t = fr.agent

const ZONE_STYLE = { color: '#C93A3A', weight: 2, dashArray: '6 6', fillColor: '#C93A3A', fillOpacity: 0.15 }
const ZONE_STYLE_SELECTED = { ...ZONE_STYLE, weight: 3, fillOpacity: 0.28 }

/**
 * Carte agent : pastilles (anneau rouge = en retard), zones de regroupement en pointillé
 * et affectation de toute une zone à un service en un clic.
 */
export default function AgentMap() {
  const [options, setOptions] = useState(null)
  const [filters, setFilters] = useState({ category: '', status: '', period: '30', service: '', overdue: false })
  const [reports, setReports] = useState(null)
  const [zones, setZones] = useState([])
  const [selection, setSelection] = useState(null) // { type: 'zone', key } | { type: 'report', id }
  const [zoneService, setZoneService] = useState('')
  const [notice, setNotice] = useState(null)
  const [error, setError] = useState(null)
  const [pending, setPending] = useState(false)

  useEffect(() => {
    api.agentOptions().then(setOptions).catch(setError)
  }, [])

  const load = useCallback(() => {
    const query = { ...filters, overdue: filters.overdue ? 'true' : '' }
    setError(null)
    return Promise.all([api.agentReports(query), api.agentZones(query)])
      .then(([list, zoneList]) => {
        setReports(list)
        setZones(zoneList)
      })
      .catch(setError)
  }, [filters])

  useEffect(() => {
    load()
  }, [load])

  const points = useMemo(() => (reports || []).map((r) => [r.latitude, r.longitude]), [reports])
  const zone = selection?.type === 'zone' ? zones.find((z) => z.key === selection.key) : null
  const report = selection?.type === 'report' ? reports?.find((r) => r.id === selection.id) : null

  function selectZone(z) {
    setSelection({ type: 'zone', key: z.key })
    setZoneService(String(z.suggested_service.id))
    setNotice(null)
  }

  async function assignZone() {
    setPending(true)
    setError(null)
    try {
      await api.agentAssignZone(
        zone.reports.map((r) => r.id),
        zoneService,
      )
      const service = options.services.find((s) => String(s.id) === zoneService)
      setNotice(t.zoneAssigned(zone.count, service.name))
      await load()
    } catch (err) {
      setError(err)
    } finally {
      setPending(false)
    }
  }

  const setFilter = (name) => (event) =>
    setFilters({ ...filters, [name]: event.target.type === 'checkbox' ? event.target.checked : event.target.value })

  return (
    <>
      <div className="agent-toolbar">
        <h1>{t.mapTitle}</h1>
        <label className="visually-hidden" htmlFor="m-category">{t.category}</label>
        <select id="m-category" className="select" value={filters.category} onChange={setFilter('category')}>
          <option value="">{t.allCategories}</option>
          {options?.categories.map((c) => (
            <option key={c.key} value={c.key}>
              {c.short_label}
            </option>
          ))}
        </select>
        <label className="visually-hidden" htmlFor="m-status">{t.status}</label>
        <select id="m-status" className="select" value={filters.status} onChange={setFilter('status')}>
          <option value="">{t.allStatuses}</option>
          <option value="new,assigned,in_progress">{t.openOnly}</option>
          {options?.statuses.map((s) => (
            <option key={s.value} value={s.value}>
              {s.label}
            </option>
          ))}
        </select>
        <label className="visually-hidden" htmlFor="m-period">Période</label>
        <select id="m-period" className="select" value={filters.period} onChange={setFilter('period')}>
          {Object.entries(t.periods).map(([days, label]) => (
            <option key={days} value={days}>
              {label}
            </option>
          ))}
          <option value="">{t.allPeriods}</option>
        </select>
        <label className="visually-hidden" htmlFor="m-service">{t.assignTo}</label>
        <select id="m-service" className="select" value={filters.service} onChange={setFilter('service')}>
          <option value="">{t.allServices}</option>
          {options?.services.map((s) => (
            <option key={s.id} value={s.id}>
              {s.name}
            </option>
          ))}
        </select>
        <label className="check">
          <input type="checkbox" checked={filters.overdue} onChange={setFilter('overdue')} />
          {t.overdueOnly}
        </label>
      </div>

      {error && (
        <p className="alert alert-error" role="alert" style={{ marginBottom: 12 }}>
          {error.message}
        </p>
      )}

      <div className="agent-map-grid">
        <section className="map-wrap" aria-label={t.mapTitle}>
          <BaseMap points={points}>
            {zones.map((z) => (
              <Circle
                key={z.key}
                center={[z.center_lat, z.center_lng]}
                radius={z.radius_m}
                pathOptions={zone?.key === z.key ? ZONE_STYLE_SELECTED : ZONE_STYLE}
                eventHandlers={{ click: () => selectZone(z) }}
              >
                <Tooltip permanent direction="top" offset={[0, -10]} className="zone-label">
                  {t.zoneLabel(z.count)}
                </Tooltip>
              </Circle>
            ))}
            {zone && <FocusOn lat={zone.center_lat} lng={zone.center_lng} zoom={17} />}
            {(reports || []).map((r) => (
              <StatusMarker
                key={r.id}
                report={r}
                overdue={r.is_overdue}
                selected={report?.id === r.id || zone?.reports.some((zr) => zr.id === r.id)}
                onSelect={() => setSelection({ type: 'report', id: r.id })}
              />
            ))}
          </BaseMap>
          <Legend showOverdue />
        </section>

        <aside className="panel" aria-live="polite">
          {zone ? (
            <>
              <div>
                <p className="field-label" style={{ margin: 0 }}>
                  {t.zoneSelected}
                </p>
                <h2>{t.zoneTitle(zone.count, zone.neighborhood)}</h2>
              </div>
              <ul style={{ listStyle: 'none', margin: 0, padding: 0, display: 'grid', gap: 12 }}>
                {zone.reports.map((r) => (
                  <li key={r.id} className="report-card-head">
                    <div>
                      <Link to={`/mairie?dossier=${r.id}`} style={{ fontWeight: 800, color: 'var(--text)' }}>
                        {r.title}
                      </Link>
                      <div className="row-sub">
                        {fr.myReports.confirmations(r.confirmations_count)} · {fr.status[r.status]}
                        {r.is_overdue && <span className="overdue"> · ⏱ {t.overdue}</span>}
                      </div>
                    </div>
                    <PriorityBadge priority={r.priority} />
                  </li>
                ))}
              </ul>
              <div className="suggestion">
                <strong>{t.zoneSuggestion}</strong>
                <span>{t.zoneSuggestionText(zone.suggested_service.name)}</span>
              </div>
              <div className="field">
                <label htmlFor="zone-service">{t.assignZoneTo}</label>
                <select id="zone-service" className="select" value={zoneService} onChange={(e) => setZoneService(e.target.value)}>
                  {options?.services.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.name}
                    </option>
                  ))}
                </select>
              </div>
              {notice && (
                <p className="alert alert-success" role="status">
                  {notice}
                </p>
              )}
              <button type="button" className="btn btn-primary btn-block" onClick={assignZone} disabled={pending || !zoneService}>
                {t.assignZone(zone.count)}
              </button>
              <Link to={`/mairie?dossier=${zone.reports[0].id}`} className="btn btn-outline btn-block">
                {t.openList}
              </Link>
            </>
          ) : report ? (
            <>
              <div className="report-card-head">
                <h2>{report.title}</h2>
                <StatusBadge status={report.status} />
              </div>
              <p className="row-sub" style={{ margin: 0 }}>
                {[report.category.short_label, report.neighborhood, report.service?.name].filter(Boolean).join(' · ')}
                {report.is_overdue && <span className="overdue"> · ⏱ {t.overdue}</span>}
              </p>
              <p style={{ margin: 0 }}>
                <PriorityBadge priority={report.priority} /> · {fr.myReports.confirmations(report.confirmations_count)}
              </p>
              <Link to={`/mairie?dossier=${report.id}`} className="btn btn-primary btn-block">
                {t.openReport}
              </Link>
            </>
          ) : (
            <>
              <p className="muted" style={{ margin: 0 }}>
                {t.mapHint}
              </p>
              {notice && (
                <p className="alert alert-success" role="status">
                  {notice}
                </p>
              )}
              <h2 style={{ fontSize: '1.05rem' }}>{t.zonesCount(zones.length)}</h2>
              <ul style={{ listStyle: 'none', margin: 0, padding: 0, display: 'grid', gap: 8 }}>
                {zones.map((z) => (
                  <li key={z.key}>
                    <button type="button" className="choice" onClick={() => selectZone(z)}>
                      {t.zoneTitle(z.count, z.neighborhood)} · {z.category.short_label}
                    </button>
                  </li>
                ))}
              </ul>
            </>
          )}
        </aside>
      </div>
    </>
  )
}

/** Zoome sur la zone choisie (le cercle de ~100 m est invisible vu de loin). */
function FocusOn({ lat, lng, zoom }) {
  const map = useMap()
  useEffect(() => {
    map.flyTo([lat, lng], Math.max(map.getZoom(), zoom), { duration: 0.6 })
  }, [map, lat, lng, zoom])
  return null
}
