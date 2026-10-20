import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api, fieldErrors } from '../../api/client'
import { useConfig } from '../../api/useConfig'
import { useAuth } from '../../auth/AuthContext'
import Field from '../../components/Field'
import { fr } from '../../i18n/fr'
import { isInBbox, nearestNeighborhood } from '../../utils/geo'

const t = fr.newReport

// Compression avant envoi : une photo de téléphone (3-5 Mo) passe à ~300 Ko.
const COMPRESSION = { maxSizeMB: 0.4, maxWidthOrHeight: 1600, useWebWorker: true, fileType: 'image/jpeg' }

export default function NewReport() {
  const { user } = useAuth()
  const { config } = useConfig()
  const navigate = useNavigate()

  const [category, setCategory] = useState(null)
  const [description, setDescription] = useState('')
  const [landmark, setLandmark] = useState('')
  const [neighborhoodId, setNeighborhoodId] = useState('')
  const [neighborhoodTouched, setNeighborhoodTouched] = useState(false)
  const [gps, setGps] = useState({ status: 'locating' }) // locating → located → ok | outside ; ou error
  const [photo, setPhoto] = useState(null) // { file, url, sizeKb }
  const [compressing, setCompressing] = useState(false)
  const [errors, setErrors] = useState({})
  const [pending, setPending] = useState(false)
  const fileInput = useRef(null)

  // --- Position GPS ---------------------------------------------------------
  const locate = useCallback(() => {
    if (!navigator.geolocation) {
      setGps({ status: 'error' })
      return
    }
    setGps({ status: 'locating' })
    navigator.geolocation.getCurrentPosition(
      ({ coords }) =>
        setGps({
          status: 'located',
          lat: coords.latitude,
          lng: coords.longitude,
          accuracy: Math.round(coords.accuracy),
        }),
      () => setGps({ status: 'error' }),
      { enableHighAccuracy: true, timeout: 15000, maximumAge: 60000 },
    )
  }, [])

  useEffect(locate, [locate])

  // Position trouvée : on vérifie qu'elle est dans la commune et on pré-remplit le quartier.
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

  // --- Photo ----------------------------------------------------------------
  useEffect(() => () => photo && URL.revokeObjectURL(photo.url), [photo])

  async function handlePhoto(event) {
    const original = event.target.files?.[0]
    event.target.value = ''
    if (!original) return
    setCompressing(true)
    setErrors((current) => ({ ...current, photo: undefined }))
    try {
      const { default: imageCompression } = await import('browser-image-compression')
      const blob = await imageCompression(original, COMPRESSION)
      const file = new File([blob], 'signalement.jpg', { type: 'image/jpeg' })
      setPhoto({ file, url: URL.createObjectURL(file), sizeKb: Math.round(file.size / 1024) })
    } catch {
      setErrors((current) => ({ ...current, photo: "Impossible de lire cette photo. Essayez-en une autre." }))
    } finally {
      setCompressing(false)
    }
  }

  // --- Envoi ----------------------------------------------------------------
  const neighborhood = config?.neighborhoods.find((n) => String(n.id) === neighborhoodId)
  const position =
    gps.status === 'ok'
      ? { lat: gps.lat, lng: gps.lng }
      : neighborhood
        ? { lat: neighborhood.center_lat, lng: neighborhood.center_lng }
        : null

  const missing = [
    !category && t.missingItems.category,
    description.trim().length < 5 && t.missingItems.description,
    !position && t.missingItems.position,
    !photo && t.missingItems.photo,
  ].filter(Boolean)

  async function handleSubmit(event) {
    event.preventDefault()
    if (missing.length || pending) return
    setPending(true)
    setErrors({})

    const data = new FormData()
    data.append('category', category)
    data.append('description', description.trim())
    data.append('latitude', position.lat.toFixed(6))
    data.append('longitude', position.lng.toFixed(6))
    data.append('landmark', landmark.trim())
    if (neighborhoodId) data.append('neighborhood', neighborhoodId)
    data.append('photo', photo.file)

    try {
      const report = await api.createReport(data)
      navigate('/mes-signalements', { state: { created: report } })
    } catch (error) {
      setErrors({ ...fieldErrors(error), general: error.message })
      setPending(false)
    }
  }

  return (
    <form className="page" onSubmit={handleSubmit} noValidate>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Link to="/" className="link-button">
          {t.cancel}
        </Link>
        <span className="muted" style={{ fontWeight: 700, fontSize: '0.9rem' }}>
          {t.connectedAs(user.first_name)}
        </span>
      </div>
      <h1 className="page-title">{t.title}</h1>

      {/* 1. Catégorie */}
      <fieldset style={{ border: 0, padding: 0, margin: 0, display: 'grid', gap: 10 }}>
        <legend className="field-label" style={{ marginBottom: 8 }}>
          {t.step1}
        </legend>
        {config?.categories.map((c) => (
          <button
            key={c.key}
            type="button"
            className="choice"
            aria-pressed={category === c.key}
            onClick={() => setCategory(c.key)}
          >
            {c.label}
          </button>
        ))}
        {errors.category && <p className="field-error">{errors.category}</p>}
      </fieldset>

      {/* 2. Description */}
      <Field
        as="textarea"
        label={t.step2}
        placeholder={t.descriptionPlaceholder}
        maxLength={1000}
        value={description}
        onChange={(event) => setDescription(event.target.value)}
        error={errors.description}
      />

      {/* 3. Position */}
      <div style={{ display: 'grid', gap: 12 }}>
        <span className="field-label">{t.step3}</span>
        <div className="position-box" role="status">
          {gps.status === 'ok' && <span className="position-pin" aria-hidden="true" />}
          <span style={{ fontWeight: 700, fontSize: '0.9rem', position: 'relative' }}>
            {gps.status === 'locating' && t.locating}
            {gps.status === 'located' && t.locating}
            {gps.status === 'ok' && t.located(gps.accuracy)}
            {gps.status === 'outside' && t.locationOutside}
            {gps.status === 'error' && t.locationFallback}
          </span>
        </div>
        {(gps.status === 'error' || gps.status === 'outside') && (
          <button type="button" className="link-button" style={{ justifySelf: 'start' }} onClick={locate}>
            {t.retryLocation}
          </button>
        )}
        {errors.latitude && <p className="field-error">{errors.latitude}</p>}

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
        <Field
          label={t.landmark}
          placeholder={t.landmarkPlaceholder}
          maxLength={200}
          value={landmark}
          onChange={(event) => setLandmark(event.target.value)}
          error={errors.landmark}
        />
      </div>

      {/* Photo obligatoire */}
      <div style={{ display: 'grid', gap: 8 }}>
        <input
          ref={fileInput}
          id="photo"
          type="file"
          accept="image/*"
          className="visually-hidden"
          onChange={handlePhoto}
        />
        {photo ? (
          <div className="photo-preview">
            <img src={photo.url} alt="Aperçu de la photo du signalement" />
            <div style={{ display: 'grid', gap: 4 }}>
              <span style={{ fontWeight: 700 }}>{t.photoReady(photo.sizeKb)}</span>
              <button type="button" className="link-button" style={{ justifySelf: 'start' }} onClick={() => fileInput.current.click()}>
                {t.changePhoto}
              </button>
            </div>
          </div>
        ) : (
          <label htmlFor="photo" className="photo-button">
            {compressing ? t.compressing : t.addPhoto}
          </label>
        )}
        {errors.photo && <p className="field-error">{errors.photo}</p>}
      </div>

      {errors.general && (
        <p className="alert alert-error" role="alert">
          {errors.general}
        </p>
      )}

      <div className="page-bottom">
        <button type="submit" className="btn btn-primary btn-block" disabled={missing.length > 0 || pending || compressing}>
          {pending ? t.sending : t.submit}
        </button>
        {missing.length > 0 && (
          <p className="muted" style={{ margin: 0, textAlign: 'center', fontSize: '0.9rem' }}>
            {t.missing}
            {missing.join(', ')}
          </p>
        )}
      </div>
    </form>
  )
}
