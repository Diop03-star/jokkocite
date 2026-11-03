import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api, fieldErrors } from '../../api/client'
import { useConfig } from '../../api/useConfig'
import { useAuth } from '../../auth/AuthContext'
import ConfirmButton from '../../components/ConfirmButton'
import Field from '../../components/Field'
import PositionPicker from '../../components/map/PositionPicker'
import { fr } from '../../i18n/fr'
import { DAKAR, haversine, isInBbox, nearestNeighborhood } from '../../utils/geo'
import { compressPhoto } from '../../utils/photo'

const t = fr.newReport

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
  const [pin, setPin] = useState(null) // position corrigée à la main sur la mini-carte
  const [nearby, setNearby] = useState([])
  const [nearbyDismissed, setNearbyDismissed] = useState(false)
  const [photo, setPhoto] = useState(null) // { file, url, sizeKb }
  const [compressing, setCompressing] = useState(false)
  const [errors, setErrors] = useState({})
  const [pending, setPending] = useState(false)
  const fileInput = useRef(null)

  // --- Position GPS ---------------------------------------------------------
  const locate = useCallback(() => {
    // Le navigateur refuse le GPS hors HTTPS (ex. serveur de dev ouvert via http://192.168…).
    if (!window.isSecureContext) {
      setGps({ status: 'error', reason: 'insecure' })
      return
    }
    if (!navigator.geolocation) {
      setGps({ status: 'error', reason: 'unsupported' })
      return
    }
    setGps({ status: 'locating' })
    const onSuccess = ({ coords }) =>
      setGps({
        status: 'located',
        lat: coords.latitude,
        lng: coords.longitude,
        accuracy: Math.round(coords.accuracy),
      })
    const reasons = { 1: 'denied', 2: 'unavailable', 3: 'timeout' }
    navigator.geolocation.getCurrentPosition(
      onSuccess,
      (error) => {
        if (error.code === error.PERMISSION_DENIED) {
          setGps({ status: 'error', reason: 'denied' })
          return
        }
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
      setPhoto(await compressPhoto(original, 'signalement.jpg'))
    } catch {
      setErrors((current) => ({ ...current, photo: "Impossible de lire cette photo. Essayez-en une autre." }))
    } finally {
      setCompressing(false)
    }
  }

  // --- Position finale : pastille déplacée > GPS > centre du quartier ----------------
  const neighborhood = config?.neighborhoods.find((n) => String(n.id) === neighborhoodId)
  const position = pin
    ? pin
    : gps.status === 'ok'
      ? { lat: gps.lat, lng: gps.lng }
      : neighborhood
        ? { lat: neighborhood.center_lat, lng: neighborhood.center_lng }
        : null

  const movePin = useCallback(
    (lat, lng) => {
      setPin({ lat, lng })
      if (!neighborhoodTouched && config) {
        const nearest = nearestNeighborhood(lat, lng, config.neighborhoods)
        if (nearest) setNeighborhoodId(String(nearest.id))
      }
    },
    [config, neighborhoodTouched],
  )

  let positionLabel = t.locating
  if (pin) positionLabel = t.pinMoved
  else if (gps.status === 'ok') positionLabel = t.located(gps.accuracy)
  else if (gps.status === 'outside')
    positionLabel = t.locationOutside(Math.round(haversine(gps.lat, gps.lng, ...DAKAR) / 1000), gps.accuracy)
  else if (gps.status === 'error')
    positionLabel = `${t.gpsErrors[gps.reason] ?? t.gpsErrors.unavailable} ${neighborhood ? t.locationFallback : t.chooseNeighborhood}`

  // --- Anti-doublon : un signalement proche de même catégorie existe-t-il déjà ? ------
  useEffect(() => {
    if (!category || !position) return
    const timer = setTimeout(() => {
      api
        .nearby({ lat: position.lat, lng: position.lng, category })
        .then(setNearby)
        .catch(() => setNearby([]))
    }, 500)
    return () => clearTimeout(timer)
  }, [category, position?.lat, position?.lng]) // eslint-disable-line react-hooks/exhaustive-deps

  // --- Envoi ----------------------------------------------------------------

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
        <PositionPicker position={position} onMove={movePin} label={positionLabel} />
        {position && (
          <p className="muted" style={{ margin: 0, fontSize: '0.85rem' }}>
            {t.dragHint}
          </p>
        )}
        {(gps.status === 'error' || gps.status === 'outside') && (
          <button
            type="button"
            className="link-button"
            style={{ justifySelf: 'start' }}
            onClick={() => {
              setPin(null)
              locate()
            }}
          >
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
              <ConfirmButton
                report={report}
                className="btn btn-outline btn-block"
                onChange={(updated) => navigate(`/signalements/${updated.id}`)}
              />
            </div>
          ))}
          <button type="button" className="link-button" onClick={() => setNearbyDismissed(true)}>
            {fr.nearby.ignore}
          </button>
        </section>
      )}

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
