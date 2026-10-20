import { useId } from 'react'

/** Champ de formulaire avec libellé et message d'erreur reliés (accessibilité). */
export default function Field({ label, error, as = 'input', ...props }) {
  const id = useId()
  const errorId = `${id}-error`
  const Component = as
  const className = as === 'textarea' ? 'textarea' : as === 'select' ? 'select' : 'input'

  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <Component
        id={id}
        className={className}
        aria-invalid={error ? 'true' : undefined}
        aria-describedby={error ? errorId : undefined}
        {...props}
      />
      {error && (
        <p id={errorId} className="field-error">
          {error}
        </p>
      )}
    </div>
  )
}
