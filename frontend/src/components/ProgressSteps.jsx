import { fr } from '../i18n/fr'

const STEPS = ['new', 'assigned', 'in_progress', 'resolved']

/** Barre en 4 étapes : Reçu → Affecté → En cours → Réglé. L'étape « En cours » est orange. */
export default function ProgressSteps({ status }) {
  const current = STEPS.indexOf(status)
  return (
    <div
      className="progress"
      role="img"
      aria-label={`Étape ${current + 1} sur 4 : ${fr.citizenStatus[status]}`}
    >
      {STEPS.map((step, index) => {
        let className = ''
        if (index < current) className = 'done'
        if (index === current) className = status === 'in_progress' ? 'current' : 'done'
        return <span key={step} className={className} />
      })}
    </div>
  )
}
