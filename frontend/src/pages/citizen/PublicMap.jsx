import { useState } from 'react'
import { Link } from 'react-router-dom'
import ApiStatus from '../../components/ApiStatus'
import CitizenHeader from '../../components/CitizenHeader'
import { fr } from '../../i18n/fr'

const FILTERS = ['all', 'proprete', 'eclairage', 'voie']

/** Carte publique (écran d'accueil). La vraie carte Leaflet arrive en phase 4. */
export default function PublicMap() {
  const [filter, setFilter] = useState('all')

  return (
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', background: 'var(--surface)' }}>
      <CitizenHeader />
      <div className="chips" style={{ padding: '0 20px 16px' }} role="group" aria-label="Filtrer par catégorie">
        {FILTERS.map((key) => (
          <button
            key={key}
            type="button"
            className="chip"
            aria-pressed={filter === key}
            onClick={() => setFilter(key)}
          >
            {fr.categories[key]}
          </button>
        ))}
      </div>

      <section
        aria-label="Carte des signalements"
        style={{ flex: 1, minHeight: 360, background: 'var(--map-bg)', position: 'relative' }}
      >
        <div
          className="card"
          style={{ position: 'absolute', top: 16, left: 16, padding: '8px 14px', display: 'flex', gap: 12 }}
        >
          <span style={{ color: 'var(--pending-text)', fontWeight: 700 }}>! {fr.publicStatus.pending}</span>
          <span style={{ color: 'var(--progress-text)', fontWeight: 700 }}>… {fr.publicStatus.progress}</span>
          <span style={{ color: 'var(--resolved-text)', fontWeight: 700 }}>✓ {fr.publicStatus.resolved}</span>
        </div>
        <p className="muted" style={{ position: 'absolute', inset: 'auto 0 24px', textAlign: 'center' }}>
          Carte OpenStreetMap : phase 4
        </p>
      </section>

      <footer className="citizen-footer">
        <Link to="/signaler" className="btn btn-primary btn-block">
          {fr.nav.report}
        </Link>
        <div style={{ marginTop: 10, textAlign: 'center' }}>
          <ApiStatus />
        </div>
      </footer>
    </div>
  )
}
