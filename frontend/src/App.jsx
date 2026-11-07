import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider } from './auth/AuthContext'
import ProtectedRoute from './auth/ProtectedRoute'
import AgentLayout from './layouts/AgentLayout'
import CitizenLayout from './layouts/CitizenLayout'
import AgentMap from './pages/agent/AgentMap'
import AgentReports from './pages/agent/AgentReports'
import Dashboard from './pages/agent/Dashboard'
import Follow from './pages/citizen/Follow'
import Login from './pages/citizen/Login'
import MyReports from './pages/citizen/MyReports'
import NewReport from './pages/citizen/NewReport'
import PublicMap from './pages/citizen/PublicMap'
import Register from './pages/citizen/Register'
import ReportDetail from './pages/citizen/ReportDetail'
import VerifyPhone from './pages/citizen/VerifyPhone'

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          {/* Citoyen (mobile) */}
          <Route element={<CitizenLayout />}>
            <Route index element={<PublicMap />} />
            <Route path="connexion" element={<Login />} />
            <Route path="inscription" element={<Register />} />
            <Route path="verification" element={<VerifyPhone />} />
            {/* Dossier public (Avant / Après) : visible sans compte */}
            <Route path="signalements/:id" element={<ReportDetail />} />
            {/* Signaler se fait sans compte ; le numéro ne sert qu'à suivre son dossier. */}
            <Route path="signaler" element={<NewReport />} />
            <Route path="suivi" element={<Follow />} />
            <Route element={<ProtectedRoute />}>
              <Route path="mes-signalements" element={<MyReports />} />
            </Route>
          </Route>

          {/* Mairie (bureau) : agents et administrateur uniquement */}
          <Route element={<ProtectedRoute roles={['agent', 'admin']} />}>
            <Route path="mairie" element={<AgentLayout />}>
              <Route index element={<AgentReports />} />
              <Route path="carte" element={<AgentMap />} />
              <Route path="tableau-de-bord" element={<Dashboard />} />
            </Route>
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
