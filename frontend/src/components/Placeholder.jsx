import { fr } from '../i18n/fr'

/** Cadre temporaire pour un écran pas encore construit. */
export default function Placeholder({ title, phase, children }) {
  return (
    <div className="placeholder">
      <p style={{ fontWeight: 700, margin: '0 0 6px' }}>
        {fr.comingSoon} : {title}
      </p>
      <p style={{ margin: 0 }}>Prévu en phase {phase}.</p>
      {children}
    </div>
  )
}
