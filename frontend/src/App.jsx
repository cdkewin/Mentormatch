import { Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./auth";
import Navbar from "./components/Navbar";
import { Loading } from "./components/ui";
import Landing from "./pages/Landing";
import Login from "./pages/Login";
import StudentHome from "./pages/StudentHome";
import MentorHome from "./pages/MentorHome";
import Dashboard from "./pages/Dashboard";

// Guards a route: requires login, and optionally a specific role.
function Protected({ role, children }) {
  const { user, role: userRole, loading } = useAuth();
  if (loading) return <Loading />;
  if (!user) return <Navigate to="/login" replace />;
  if (role && userRole !== role) {
    // Send users to their own home if they hit the wrong role's page.
    return <Navigate to={userRole === "mentor" ? "/mentor" : "/student"} replace />;
  }
  return children;
}

export default function App() {
  return (
    <div className="flex min-h-full flex-col">
      <Navbar />
      <main className="flex-1">
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/login" element={<Login />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route
            path="/student"
            element={
              <Protected role="student">
                <StudentHome />
              </Protected>
            }
          />
          <Route
            path="/mentor"
            element={
              <Protected role="mentor">
                <MentorHome />
              </Protected>
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
      <footer className="border-t border-navy-100 bg-white py-6 text-center text-xs text-navy-600/70">
        MentorMatch · SAS Mentorship Platform · non-profit MVP
      </footer>
    </div>
  );
}
