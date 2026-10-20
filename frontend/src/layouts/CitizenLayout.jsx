import { Outlet } from 'react-router-dom'

/** Cadre mobile des écrans citoyens ; chaque page affiche son propre en-tête. */
export default function CitizenLayout() {
  return (
    <div className="citizen-shell">
      <main className="citizen-main">
        <Outlet />
      </main>
    </div>
  )
}
