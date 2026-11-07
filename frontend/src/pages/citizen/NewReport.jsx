import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api, fieldErrors } from '../../api/client'
import { useConfig } from '../../api/useConfig'
import { useAuth } from '../../auth/AuthContext'
import ConfirmButton from '../../components/ConfirmButton'
import Field from '../../components/Field'
import { CameraIcon, CheckIcon, GalleryIcon, SparkIcon } from '../../components/Icons'
import { fr } from '../../i18n/fr'
import { DAKAR, haversine, isInBbox, nearestNeighborhood } from '../../utils/geo'
import { saveFollow } from '../../utils/follow'
import { compressPhoto } from '../../utils/photo'

const t = fr.newReport

/**
 * Signaler en photo : 1. prendre ou choisir la photo → 2. l'IA propose titre, catégorie et description
 * → 3. l'habitant vérifie et envoie, avec ou sans compte → 4. il peut ensuite suivre son dossier.
 * La position est prise en arrière-plan (GPS, sinon le quartier choisi).
 */
export default function NewReport() {
  const { user } = useAuth()
  const { config } = useConfig()
  const navigate = useNavigate()

  const [step, setStep] = useState('photo') // photo → analyzing → form → sent
  const [photo, setPhoto] = useState(null) // { file, url, sizeKb }
  const [byAi, setByAi] = useState(false)
  const [title, setTitle] = useState('')
  const [category, setCategory] = useState(null)
  const [description, setDescription] = useState('')
  const [neighborhoodId, setNeighborhoodId] = useState('')
  const [neighborhoodTouched, setNeighborhoodTouched] = useState(false)
  const [gps, setGps] = useState({ status: 'locating' }) // locating → located → ok | outside ; ou error
  const [nearby, setNearby] = useState([])
  const [nearbyDismissed, setNearbyDismissed] = useState(false)
  const [errors, setErrors] = useState({})
  const [pending, setPending] = useState(false)
  const [sent, setSent] = useState(null)
  const cameraInput = useRef(null)
  const galleryInput = useRef(null)

  // --- Position GPS, en arrière-plan ------------------------------------------
  const locate = useCallback(() => {
    if (!window.isSecureContext) return setGps({ status: 'error', reason: 'insecure' })
    if (!navigator.geolocation) return setGps({ status: 'error', reason: 'unsupported' })
    setGps({ status: 'locating' })
    const onSuccess = ({ coords }) =>
      setGps({ status: 'located', lat: coords.latitude, lng: coords.longitude, accuracy: Math.round(coords.accuracy) })
    const reasons = { 1: 'denied', 2: 'unavailable', 3: 'timeout' }
    navigator.geolocation.getCurrentPosition(
      onSuccess,
      (error) => {
        if (error.code === error.PERMISSION_DENIED) return setGps({ status: 'error', reason: 'denied' })
        // Le GPS précis échoue souvent en intérieur : second essai avec le Wi-Fi et le réseau.
        navigator.geolocation.getCurrentPosition(
          onSuccess,
          (retryError) => setGps({ status: 'error', reason: reasons[retryError.code] ?? 'unavailable' }),
          { enableHighAccuracy: false, timeout: 20000, maximumAge: 300000 },
        )
      },
      { enableHighAccuracy: true, timeout: 15000, maximumAge: 60000 },
    )
  }, [])

  useEffect(locate, [locate])

  useEffect(() => {
    if (gps.status !== 'located' || !config) return
    if (!isInBbox(gps.lat, gps.lng, config.bbox)) {
      setGps((current) => ({ ...current, status: 'outside' }))
      return
    }
    setGps((current) => ({ ...current, status: 'ok' }))
    if (!neighborhoodTouched) {
      const nearest = nearestNeighborhood(gps.lat, gps.lng, config.neighborhoods)
      if (nearest) setNeighborhoodId(String(nearest.id))
    }
  }, [gps.status, gps.lat, gps.lng, config, neighborhoodTouched])

  const neighborhood = config?.neighborhoods.find((n) => String(n.id) === neighborhoodId)
  const position =
    gps.status === 'ok'
      ? { lat: gps.lat, lng: gps.lng }
      : neighborhood
        ? { lat: neighborhood.center_lat, lng: neighborhood.center_lng }
        : null

  let positionLabel = t.locating
  if (gps.status === 'ok') positionLabel = t.located(gps.accuracy)
  else if (gps.status === 'outside')
    positionLabel = t.locationOutside(Math.round(haversine(gps.lat, gps.lng, ...DAKAR) / 1000), gps.accuracy)
  else if (gps.status === 'error')
    positionLabel = `${t.gpsErrors[gps.reason] ?? t.gpsErrors.unavailable} ${neighborhood ? t.locationFallback : t.chooseNeighborhood}`

  // --- Photo, puis suggestion de l'IA -----------------------------------------
  useEffect(() => () => photo && URL.revokeObjectURL(photo.url), [photo])

  async function handlePhoto(event) {
    const original = event.target.files?.[0]
    event.target.value = ''
    if (!original) return
    setErrors({})
    let compressed
    try {
      compressed = await compressPhoto(original, 'signalement.jpg')
    } catch {
      setErrors({ photo: 'Impossible de lire cette photo. Essayez-en une autre.' })
      return
    }
    setPhoto(compressed)
    setStep('analyzing')

    const data = new FormData()
    data.append('photo', compressed.file)
    try {
      const suggestion = await api.suggestReport(data)
      setByAi(suggestion.by_ai)
      if (suggestion.title) setTitle(suggestion.title)
      if (suggestion.category) setCategory(suggestion.category)
      if (suggestion.description) setDescription(suggestion.description)
    } catch {
      setByAi(false)
    }
    setStep('form')
  }

  // --- Anti-doublon : un signalement proche de même catégorie existe-t-il déjà ? ------
  useEffect(() => {
    if (step !== 'form' || !category || !position) return
    const timer = setTimeout(() => {
      api
        .nearby({ lat: position.lat, lng: position.lng, category })
        .then(setNearby)
        .catch(() => setNearby([]))
    }, 500)
    return () => clearTimeout(timer)
  }, [step, category, position?.lat, position?.lng]) // eslint-disable-line react-hooks/exhaustive-deps

  // --- Envoi ----------------------------------------------------------------
  const missing = [
    !category && t.missingItems.category,
    description.trim().length < 5 && t.missingItems.description,
    !position && t.missingItems.position,
  ].filter(Boolean)

  async function handleSubmit(event) {
    event.preventDefault()
    if (missing.length || pending) return
    setPending(true)
    setErrors({})

    const data = new FormData()
    data.append('category', category)
    data.append('title', title.trim())
    data.append('description', description.trim())
    data.append('latitude', position.lat.toFixed(6))
    data.append('longitude', position.lng.toFixed(6))
    if (neighborhoodId) data.append('neighborhood', neighborhoodId)
    data.append('photo', photo.file)

    try {
      const report = await api.createReport(data)
      if (user && user.role === 'citizen') {
        navigate('/mes-signalements', { state: { created: report } })
        return
      }
      if (report.follow_token) saveFollow(report.id, report.follow_token)
      setSent(report)
      setStep('sent')
      window.scrollTo(0, 0)
    } catch (error) {
      setErrors({ ...fieldErrors(error), general: error.message })
      setPending(false)
    }
  }

  const photoInputs = (
    <>
      <input
        ref={cameraInput}
        type="file"
        accept="image/*"
        capture="environment"
        className="visually-hidden"
        tabIndex={-1}
        aria-hidden="true"
        onChange={handlePhoto}
      />
      <input
        ref={galleryInput}
        type="file"
        accept="image/*"
        className="visually-hidden"
        tabIndex={-1}
        aria-hidden="true"
        onChange={handlePhoto}
      />
    </>
  )

  // 1. Prendre ou choisir la photo
  if (step === 'photo') {
    return (
      <div className="page">
        {photoInputs}
        <Link to="/" className="link-button" style={{ justifySelf: 'start' }}>
          {t.cancel}
        </Link>
        <div>
          <h1 className="page-title">{t.photoTitle}</h1>
          <p className="muted" style={{ margin: 0 }}>
            {t.photoIntro}
          </p>
        </div>
        <button type="button" className="photo-choice photo-choice-primary" onClick={() => cameraInput.current.click()}>
          <span className="photo-choice-icon">
            <CameraIcon />
          </span>
          <span className="photo-choice-text">
            <strong>{t.takePhoto}</strong>
            <span>{t.takePhotoSub}</span>
          </span>
        </button>
        <button type="button" className="photo-choice" onClick={() => galleryInput.current.click()}>
          <span className="photo-choice-icon">
            <GalleryIcon />
          </span>
          <span className="photo-choice-text">
            <strong>{t.pickPhoto}</strong>
            <span>{t.pickPhotoSub}</span>
          </span>
        </button>
        {errors.photo && <p className="field-error">{errors.photo}</p>}
        <p className="muted" role="note" style={{ margin: 0, fontSize: '0.9rem' }}>
          <strong>{fr.emergency.title}</strong> {fr.emergency.text}
        </p>
      </div>
    )
  }

  // 2. L'IA analyse la photo
  if (step === 'analyzing') {
    return (
      <div className="page" aria-busy="true">
        <img src={photo.url} alt="Votre photo" className="photo-hero" />
        <section className="card" style={{ display: 'grid', gap: 14 }} aria-live="polite">
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <span className="ai-icon">
              <SparkIcon />
            </span>
            <div>
              <strong style={{ display: 'block', fontSize: '1.05rem' }}>{t.analyzing}</strong>
              <span className="muted">{t.analyzingSub}</span>
            </div>
          </div>
          <ul className="ai-steps">
            <li className="done">
              <CheckIcon /> {t.stepPhotoReceived}
            </li>
            <li className="current">
              <span className="spinner" aria-hidden="true" /> {t.stepRecognize}
            </li>
            <li>
              <span className="dot" aria-hidden="true" /> {t.stepWrite}
            </li>
          </ul>
        </section>
      </div>
    )
  }

  // 4. Envoyé
  if (step === 'sent') {
    return (
      <div className="page" style={{ textAlign: 'center' }}>
        <span className="sent-check">
          <CheckIcon />
        </span>
        <div>
          <h1 className="page-title">{t.sentTitle}</h1>
          <p className="muted" style={{ margin: 0 }}>
            {t.sentIntro}
          </p>
        </div>
        <section className="card" style={{ display: 'grid', gap: 6, textAlign: 'left' }}>
          <span className="eyebrow">{sent.category?.label ?? ''}</span>
          <strong style={{ fontSize: '1.05rem' }}>{sent.title}</strong>
          <span className="muted">{t.reportNumber(sent.id)}</span>
        </section>
        {sent.follow_token && (
          <section className="card follow-card" style={{ display: 'grid', gap: 12, textAlign: 'left' }}>
            <div>
              <strong style={{ display: 'block' }}>{t.followTitle}</strong>
              <span className="muted">{t.followIntro}</span>
            </div>
            <Link to="/suivi" state={{ follow: { id: sent.id, token: sent.follow_token } }} className="btn btn-outline btn-block">
              {t.followButton}
            </Link>
          </section>
        )}
        <div className="page-bottom">
          <Link to="/" className="btn btn-primary btn-block">
            {t.backToMap}
          </Link>
        </div>
      </div>
    )
  }

  // 3. Vérifier la proposition de l'IA, puis envoyer
  return (
    <form className="page" onSubmit={handleSubmit} noValidate>
      {photoInputs}
      <div className="photo-preview">
        <img src={photo.url} alt="Aperçu de la photo du signalement" />
        <div style={{ display: 'grid', gap: 6 }}>
          {byAi ? (
            <span className="ai-badge">
              <SparkIcon /> {t.aiBadge}
            </span>
          ) : null}
          <span className="muted" style={{ fontSize: '0.9rem' }}>
            {byAi ? t.aiCheck : t.aiNone}
          </span>
        </div>
      </div>

      <Field
        label={t.titleLabel}
        placeholder={t.titlePlaceholder}
        maxLength={120}
        value={title}
        onChange={(event) => setTitle(event.target.value)}
        error={errors.title}
      />

      <fieldset style={{ border: 0, padding: 0, margin: 0 }}>
        <legend className="field-label" style={{ marginBottom: 8 }}>
          {t.categoryLabel}
        </legend>
        {/* Retour à la ligne : avec 7 catégories, un défilement horizontal en cacherait la moitié. */}
        <div className="chips" style={{ flexWrap: 'wrap' }}>
          {config?.categories.map((c) => (
            <button
              key={c.key}
              type="button"
              className="chip"
              aria-pressed={category === c.key}
              onClick={() => setCategory(c.key)}
            >
              {c.short_label || c.label}
            </button>
          ))}
        </div>
        {errors.category && <p className="field-error">{errors.category}</p>}
        {category === 'hors_mairie' && (
          <p
            className="alert"
            role="note"
            style={{ marginTop: 10, fontWeight: 400, background: 'var(--progress-bg)', color: 'var(--progress-text)' }}
          >
            <strong style={{ display: 'block' }}>{fr.outsideMairie.title}</strong>
            {fr.outsideMairie.text}
          </p>
        )}
      </fieldset>

      <Field
        as="textarea"
        label={t.descriptionLabel}
        placeholder={t.descriptionPlaceholder}
        maxLength={1000}
        value={description}
        onChange={(event) => setDescription(event.target.value)}
        error={errors.description}
      />

      <div style={{ display: 'grid', gap: 8 }}>
        <span className="field-label">{t.placeLabel}</span>
        <p className="muted" style={{ margin: 0, fontSize: '0.9rem' }}>
          {positionLabel}
        </p>
        {gps.status !== 'ok' && (
          <Field
            as="select"
            label={t.neighborhood}
            value={neighborhoodId}
            onChange={(event) => {
              setNeighborhoodId(event.target.value)
              setNeighborhoodTouched(true)
            }}
            error={errors.neighborhood}
          >
            <option value="">{t.neighborhoodPlaceholder}</option>
            {config?.neighborhoods.map((n) => (
              <option key={n.id} value={n.id}>
                {n.name}
              </option>
            ))}
          </Field>
        )}
        {(gps.status === 'error' || gps.status === 'outside') && (
          <button type="button" className="link-button" style={{ justifySelf: 'start' }} onClick={locate}>
            {t.retryLocation}
          </button>
        )}
        {errors.latitude && <p className="field-error">{errors.latitude}</p>}
      </div>

      {/* Déjà signalé tout près ? Mieux vaut confirmer que créer un doublon. */}
      {nearby.length > 0 && !nearbyDismissed && (
        <section className="card" style={{ display: 'grid', gap: 10, border: '2px solid var(--progress)' }} aria-live="polite">
          <h2 style={{ fontSize: '1.15rem' }}>{fr.nearby.title}</h2>
          <p className="muted" style={{ margin: 0 }}>
            {fr.nearby.intro}
          </p>
          {nearby.map((report) => (
            <div key={report.id} style={{ display: 'grid', gap: 6, paddingTop: 8, borderTop: '1px solid var(--border)' }}>
              <strong>{report.title}</strong>
              <span className="row-sub">
                {fr.nearby.distance(Math.round(haversine(position.lat, position.lng, report.latitude, report.longitude)))}
                {' · '}
                {fr.citizenStatus[report.status]}
              </span>
              {user ? (
                <ConfirmButton
                  report={report}
                  className="btn btn-outline btn-block"
                  onChange={(updated) => navigate(`/signalements/${updated.id}`)}
                />
              ) : (
                <Link to={`/signalements/${report.id}`} className="btn btn-outline btn-block">
                  {fr.map.seeReport}
                </Link>
              )}
            </div>
          ))}
          <button type="button" className="link-button" onClick={() => setNearbyDismissed(true)}>
            {fr.nearby.ignore}
          </button>
        </section>
      )}

      {errors.general && (
        <p className="alert alert-error" role="alert">
          {errors.general}
        </p>
      )}

      <div className="page-bottom">
        <button type="submit" className="btn btn-primary btn-block" disabled={missing.length > 0 || pending}>
          {pending ? t.sending : t.submit}
        </button>
        {missing.length > 0 && (
          <p className="muted" style={{ margin: 0, textAlign: 'center', fontSize: '0.9rem' }}>
            {t.missing}
            {missing.join(', ')}
          </p>
        )}
        <button type="button" className="link-button" onClick={() => galleryInput.current.click()}>
          {t.changePhotoLink}
        </button>
      </div>
    </form>
  )
}
