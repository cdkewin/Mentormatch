import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";
import { Wordmark } from "./Logo";
import { Button } from "./ui";

export default function Navbar() {
  const { user, role, logout } = useAuth();
  const navigate = useNavigate();

  const homePath = role === "mentor" ? "/mentor" : role === "student" ? "/student" : "/";

  function handleLogout() {
    logout();
    navigate("/");
  }

  return (
    <header className="sticky top-0 z-10 border-b border-navy-100 bg-white/80 backdrop-blur">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-3">
        <Link to={homePath}>
          <Wordmark size={30} />
        </Link>
        <nav className="flex items-center gap-2">
          <Link to="/dashboard">
            <Button variant="ghost">Dashboard</Button>
          </Link>
          {user ? (
            <>
              <Link to={homePath}>
                <Button variant="ghost">
                  {role === "mentor" ? "My mentees" : "Find a mentor"}
                </Button>
              </Link>
              <span className="hidden text-sm text-navy-600 sm:inline">
                {user.user.name}
              </span>
              <Button variant="outline" onClick={handleLogout}>
                Log out
              </Button>
            </>
          ) : (
            <Link to="/login">
              <Button variant="primary">Log in</Button>
            </Link>
          )}
        </nav>
      </div>
    </header>
  );
}
