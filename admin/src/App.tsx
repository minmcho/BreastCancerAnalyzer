import { Routes, Route, Navigate } from "react-router-dom";
import Layout from "./components/common/Layout";
import DashboardPage from "./pages/DashboardPage";
import ModelsPage from "./pages/ModelsPage";
import FinetunePage from "./pages/FinetunePage";
import TrainingPage from "./pages/TrainingPage";
import ExperimentsPage from "./pages/ExperimentsPage";
import MonitoringPage from "./pages/MonitoringPage";
import LoginPage from "./pages/LoginPage";

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const token = localStorage.getItem("admin_token");
  if (!token) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route
        path="/*"
        element={
          <ProtectedRoute>
            <Layout>
              <Routes>
                <Route path="/" element={<DashboardPage />} />
                <Route path="/models" element={<ModelsPage />} />
                <Route path="/finetune" element={<FinetunePage />} />
                <Route path="/training" element={<TrainingPage />} />
                <Route path="/experiments" element={<ExperimentsPage />} />
                <Route path="/monitoring" element={<MonitoringPage />} />
              </Routes>
            </Layout>
          </ProtectedRoute>
        }
      />
    </Routes>
  );
}
