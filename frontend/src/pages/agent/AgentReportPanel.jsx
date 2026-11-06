import { useEffect, useRef, useState } from 'react'
import { api, fieldErrors } from '../../api/client'
import { PriorityBadge, StatusBadge } from '../../components/Badges'
import Field from '../../components/Field'
import { fr } from '../../i18n/fr'
import { formatPhone, formatRelativeDate } from '../../utils/format'
import { compressPhoto } from '../../utils/photo'

const t = fr.agent

function formatDateTime(iso) {
  return new Date(iso).toLocaleString('fr-FR', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })
}

/**
 * Panneau de détail d'un dossier : vérifier, corriger la catégorie, affecter,
 * changer le statut, commenter, ajouter la preuve, puis « Enregistrer » (tout ou rien).
 * Le parent change la clé (key) après chaque enregistrement : le formulaire repart
 * des nouvelles valeurs, et `initialNotice` affiche le message de confirmation.
 */
export default function AgentReportPanel({ report, options, onSaved, initialNotice = null }) {
  const [category, setCategory] = useState(report.category.key)
  const [editCategory, setEditCategory] = useState(false)
  const [service, setService] = useState(String(report.service?.id ?? ''))
  const [agent, setAgent] = useState(String(report.assigned_agent?.id ?? ''))
  const [status, setStatus] = useState(report.status)
  const [comment, setComment] = useState('')
  const [proof, setProof] = useState(null)
  const [compressing, setCompressing] = useState(false)
  const [errors, setErrors] = useState({})
  const [notice, setNotice] = useState(initialNotice)
  const [pending, setPending] = useState(false)
  const fileInput = useRef(null)

  useEffect(() => () => proof && URL.revokeObjectURL(proof.url), [proof])

  const needsProof = status === 'resolved' && report.status !== 'resolved' && !report.has_proof && !proof
  const suggested = report.suggested_category ?? report.category
  const agents = options.agents.filter((a) => !service || !a.service || String(a.service) === service)

  async function handleProof(event) {
    const original = event.target.files?.[0]
    event.target.value = ''
    if (!original) return
    setCompressing(true)
    try {
      setProof(await compressPhoto(original, 'preuve.jpg'))
    } catch {
      setErrors({ proof_photo: "Impossible de lire cette photo." })
    } finally {
      setCompressing(false)
    }
  }

  const [analyzing, setAnalyzing] = useState(false)

  async function reanalyze() {
    setAnalyzing(true)
    setErrors({})
    try {
      const updated = await api.agentAnalyze(report.id)
      onSaved(updated, updated.ai_by_model ? t.analyzed : t.analyzedFallback(updated.ai_failure))
    } catch (error) {
      setErrors({ general: error.message })
      setAnalyzing(false)
    }
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setErrors({})
    setNotice(null)

    // On n'envoie que ce qui a changé.
    const data = new FormData()
    if (category !== report.category.key) data.append('category', category)
    if (service && service !== String(report.service?.id ?? '')) data.append('assigned_service', service)
    if (agent !== String(report.assigned_agent?.id ?? '')) data.append('assigned_agent', agent)
    if (status !== report.status) data.append('status', status)
    if (comment.trim()) data.append('comment', comment.trim())
    if (proof) data.append('proof_photo', proof.file)

    if ([...data.keys()].length === 0) {
      setNotice(t.nothingToSave)
      return
    }

    setPending(true)
    try {
      const updated = await api.agentUpdate(report.id, data)
      onSaved(updated, t.saved)
    } catch (error) {
      setErrors({ ...fieldErrors(error), general: error.message })
      setPending(false)
    }
  }

  return (
    <form
      id="agent-panel"
      className="panel"
      onSubmit={handleSubmit}
      onChange={() => notice && setNotice(null)}
      aria-label={`Dossier ${report.title}`}
    >
      <div className="report-card-head">
        <h2>{report.title}</h2>
        <StatusBadge status={report.status} />
      </div>
      <p className="row-sub" style={{ margin: 0 }}>
        {[report.category.short_label, report.neighborhood, report.landmark].filter(Boolean).join(' · ')}
        <br />
        {t.reportedBy(report.reporter.full_name, formatPhone(report.reporter.phone))} · {formatRelativeDate(report.created_at)}
        <br />
        {t.due(formatDateTime(report.due_at))}
        {report.is_overdue && <span className="overdue"> · ⏱ {t.overdue}</span>}
        {report.citizen_claim && (
          <>
            <br />
            <strong>
              {t.citizenClaimDetail(
                report.citizen_claim.by,
                new Date(report.citizen_claim.until).toLocaleString('fr-FR', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }),
              )}
            </strong>
          </>
        )}
        {report.resolved_by_citizen && report.status === 'resolved' && (
          <>
            <br />
            <strong>{t.resolvedByCitizen}</strong>
          </>
        )}
      </p>

      <a href={report.photo} target="_blank" rel="noreferrer">
        <img className="panel-photo" src={report.photo} alt={t.citizenPhoto} />
      </a>
      <p style={{ margin: 0 }}>{report.description}</p>

      {/* Suggestion automatique (IA ou mots-clés) : l'agent garde toujours la main */}
      <div className="suggestion">
        <div className="report-card-head" style={{ alignItems: 'center' }}>
          <strong>{t.suggestion}</strong>
          <span className="badge" style={{ background: '#fff', color: 'var(--brand)' }} title={report.ai_source}>
            {report.ai_by_model ? t.aiBadge : t.keywordsBadge}
          </span>
        </div>
        {report.ai_summary && <p style={{ margin: 0 }}>{report.ai_summary}</p>}
        {report.suggested_category && report.suggested_category.key !== report.category.key ? (
          <p style={{ margin: 0, fontWeight: 700 }}>
            {t.aiSuggestsOther(report.suggested_category.short_label, report.category.short_label)}{' '}
            <button
              type="button"
              className="link-button"
              style={{ minHeight: 32 }}
              onClick={() => {
                setCategory(report.suggested_category.key)
                setEditCategory(true)
              }}
            >
              {t.apply}
            </button>
          </p>
        ) : (
          <span>{t.suggestionCategory(suggested.short_label)}</span>
        )}
        {report.ai_risk && report.ai_risk !== 'aucun' && (
          <p style={{ margin: 0, color: report.ai_risk === 'élevé' ? 'var(--pending-text)' : 'var(--progress-text)', fontWeight: 700 }}>
            ⚠ {t.risk(report.ai_risk)}
            {report.ai_risk_reason && ` : ${report.ai_risk_reason}`}
          </p>
        )}
        {report.ai_relevant === false && (
          <p style={{ margin: 0, color: 'var(--pending-text)', fontWeight: 700 }}>{t.notRelevant}</p>
        )}
        <span style={{ marginTop: 6 }}>
          {t.suggestionPriority(fr.priority[report.priority])} <PriorityBadge priority={report.priority} />
          <span className="muted"> · {t.priorityRules}</span>
        </span>
        <ul>
          {report.priority_reasons.map((reason) => (
            <li key={reason}>{reason}</li>
          ))}
        </ul>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 16 }}>
          {!editCategory && (
            <button type="button" className="link-button" style={{ minHeight: 32 }} onClick={() => setEditCategory(true)}>
              {t.edit}
            </button>
          )}
          <button type="button" className="link-button" style={{ minHeight: 32 }} onClick={reanalyze} disabled={analyzing}>
            {analyzing ? t.analyzing : t.reanalyze}
          </button>
        </div>
      </div>

      {editCategory && (
        <Field as="select" label={t.category} value={category} onChange={(e) => setCategory(e.target.value)} error={errors.category}>
          {options.categories.map((c) => (
            <option key={c.key} value={c.key}>
              {c.label}
            </option>
          ))}
        </Field>
      )}

      <Field as="select" label={t.assignTo} value={service} onChange={(e) => setService(e.target.value)} error={errors.assigned_service}>
        {options.services.map((s) => (
          <option key={s.id} value={s.id}>
            {s.name}
          </option>
        ))}
      </Field>
      <Field as="select" label={t.agent} value={agent} onChange={(e) => setAgent(e.target.value)} error={errors.assigned_agent}>
        <option value="">{t.noAgent}</option>
        {agents.map((a) => (
          <option key={a.id} value={a.id}>
            {a.full_name}
          </option>
        ))}
      </Field>
      <Field as="select" label={t.status} value={status} onChange={(e) => setStatus(e.target.value)} error={errors.status}>
        {options.statuses.map((s) => (
          <option key={s.value} value={s.value} disabled={s.value === 'new' && report.status !== 'new'}>
            {s.label}
          </option>
        ))}
      </Field>
      <Field
        as="textarea"
        label={t.comment}
        placeholder={t.comment}
        value={comment}
        onChange={(e) => setComment(e.target.value)}
        error={errors.comment}
      />

      {/* Photo de preuve (obligatoire pour « Réglé ») */}
      <input ref={fileInput} type="file" accept="image/*" className="visually-hidden" onChange={handleProof} tabIndex={-1} />
      {proof ? (
        <div className="photo-preview" style={{ background: 'var(--bg)' }}>
          <img src={proof.url} alt="Aperçu de la photo de preuve" />
          <div style={{ display: 'grid', gap: 4 }}>
            <span style={{ fontWeight: 700 }}>{t.proofReady(proof.sizeKb)}</span>
            <button type="button" className="link-button" style={{ justifySelf: 'start' }} onClick={() => fileInput.current.click()}>
              {t.changeProof}
            </button>
          </div>
        </div>
      ) : (
        <button type="button" className="btn btn-outline btn-block" onClick={() => fileInput.current.click()} disabled={compressing}>
          {compressing ? fr.newReport.compressing : t.addProof}
        </button>
      )}
      {report.has_proof && !proof && <p className="row-sub" style={{ margin: 0 }}>✓ {t.proofExisting}</p>}
      {errors.proof_photo && <p className="field-error">{errors.proof_photo}</p>}
      {needsProof && (
        <p className="alert alert-error" role="alert">
          {t.proofRequired}
        </p>
      )}
      {errors.general && !errors.status && !errors.category && (
        <p className="alert alert-error" role="alert">
          {errors.general}
        </p>
      )}
      {notice && (
        <p className="alert alert-success" role="status">
          {notice}
        </p>
      )}

      <button type="submit" className="btn btn-primary btn-block" disabled={pending || compressing || needsProof}>
        {pending ? t.saving : t.save}
      </button>

      <section aria-labelledby={`history-${report.id}`}>
        <h3 id={`history-${report.id}`} style={{ fontSize: '1rem', marginBottom: 10 }}>
          {t.history}
        </h3>
        <ol className="timeline">
          {[...report.events].reverse().map((event) => (
            <li key={event.id}>
              <strong>{event.to_status ? `${event.type_label} → ${fr.status[event.to_status]}` : event.type_label}</strong>
              <div className="row-sub">
                {event.actor_name ?? '—'} · {formatDateTime(event.created_at)}
              </div>
              {event.comment && <p style={{ margin: '4px 0 0' }}>{event.comment}</p>}
              {event.photo && (
                <a href={event.photo} target="_blank" rel="noreferrer">
                  <img src={event.photo} alt="Photo de preuve" />
                </a>
              )}
            </li>
          ))}
        </ol>
      </section>
    </form>
  )
}
