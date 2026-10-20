/** « 771234567 » → « 77 123 45 67 » */
export function formatPhone(phone) {
  const d = String(phone || '').replace(/\D/g, '')
  return d.length === 9 ? `${d.slice(0, 2)} ${d.slice(2, 5)} ${d.slice(5, 7)} ${d.slice(7)}` : phone
}

const relative = new Intl.RelativeTimeFormat('fr', { numeric: 'auto' })

/** « aujourd'hui », « hier », « il y a 3 jours », puis la date. */
export function formatRelativeDate(iso) {
  const date = new Date(iso)
  const days = Math.round((startOfDay(date) - startOfDay(new Date())) / 86_400_000)
  if (days > -7) return relative.format(days, 'day')
  return date.toLocaleDateString('fr-FR', { day: 'numeric', month: 'short' })
}

function startOfDay(date) {
  return new Date(date.getFullYear(), date.getMonth(), date.getDate())
}
