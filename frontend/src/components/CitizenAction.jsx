import { useEffect, useRef, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { api } from '../api/client'
import { useAuth } from '../auth/AuthContext'
import { fr } from '../i18n/fr'
import { compressPhoto } from '../utils/photo'

const t = fr.detail.action

function formatDeadline(iso) {
  return new Date(iso).toLocaleString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' })
}

/**
 * « Je m'en occupe » : un habitant règle lui-même un petit problème de propreté.
 * La prise en charge ne bloque jamais la mairie et expire au bout de 48 h ;
 * le dossier ne passe à « Réglé » qu'avec une photo de preuve.
 */
export default function CitizenAction({ report, onChange }) {
  const { user } = useAuth()
  const location = useLocation()
  const [photo, setPhoto] = useState(null) // { file, url }
  const [comment, setComment] = useState('')
  const [pending, setPending] = useState(false)
  const [error, setError] = useState(null)
  const [notice, setNotice] = useState(null)
  const fileInput = useRef(null)

  useEffect(() => () => photo && URL.revokeObjectURL(photo.url), [photo])

  if (!report.citizen_action_allowed || (user && user.role !== 'citizen')) return null

  async function run(request, message) {
    setPending(true)
    setError(null)
    try {
      onChange(await request())
      setNotice(message)
    } catch (err) {
      setError(err)
    } finally {
      setPending(false)
    }
  }

  async function handlePhoto(event) {
    const original = event.target.files?.[0]
    event.target.value = ''
    if (!original) return
    try {
      setPhoto(await compressPhoto(original, 'preuve.jpg'))
    } catch {
      setError(new Error('Impossible de lire cette photo. Essayez-en une autre.'))
    }
  }

  function sendProof() {
    const form = new FormData()
    form.append('proof_photo', photo.file)
    if (comment.trim()) form.append('comment', comment.trim())
    return run(() => api.citizenResolve(report.id, form), t.resolved)
  }

  const claim = report.claim
  let body
  if (claim?.by_me) {
    body = (
      <>
        <p style={{ margin: 0, fontWeight: 700 }}>{t.mine(formatDeadline(claim.until))}</p>
        {photo && <img src={photo.url} alt="" style={{ width: '100%', maxHeight: 220, objectFit: 'cover', borderRadius: 'var(--radius-sm)' }} />}
        <input ref={fileInput} type="file" accept="image/*" capture="environment" hidden onChange={handlePhoto} />
        <button type="button" className="btn btn-outline btn-block" onClick={() => fileInput.current.click()}>
          {photo ? t.changePhoto : t.addPhoto}
        </button>
        <label className="visually-hidden" htmlFor="citizen-comment">
          {t.commentPlaceholder}
        </label>
        <input
          id="citizen-comment"
          className="input"
          maxLength={500}
          placeholder={t.commentPlaceholder}
          value={comment}
          onChange={(event) => setComment(event.target.value)}
        />
        <button type="button" className="btn btn-primary btn-block" disabled={!photo || pending} onClick={sendProof}>
          {t.send}
        </button>
        <button
          type="button"
          className="link-button"
          disabled={pending}
          onClick={() => run(() => api.releaseClaim(report.id), t.released)}
        >
          {t.release}
        </button>
      </>
    )
  } else if (claim) {
    body = <p style={{ margin: 0, fontWeight: 700 }}>{t.claimedByOther(formatDeadline(claim.until))}</p>
  } else {
    body = (
      <>
        <p className="muted" style={{ margin: 0 }}>
          {t.intro}
        </p>
        {user ? (
          <button
            type="button"
            className="btn btn-outline btn-block"
            disabled={pending}
            onClick={() => run(() => api.claim(report.id), t.claimed)}
          >
            🤝 {t.claim}
          </button>
        ) : (
          <Link to="/connexion" state={{ from: location.pathname }} className="btn btn-outline btn-block">
            🤝 {t.loginToClaim}
          </Link>
        )}
      </>
    )
  }

  return (
    <section className="card" style={{ display: 'grid', gap: 10 }} aria-label={t.title}>
      <p className="field-label" style={{ margin: 0 }}>
        {t.title}
      </p>
      {body}
      {notice && (
        <p className="alert alert-success" role="status">
          {notice}
        </p>
      )}
      {error && (
        <p className="alert alert-error" role="alert">
          {error.message}
        </p>
      )}
    </section>
  )
}
