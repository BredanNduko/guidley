import { BookOpen } from "lucide-react";
import { NavLink } from "react-router-dom";

export default function Header() {
  return (
    <header className="header">
      <div className="header-inner">
        <div className="brand">
          <span className="brand-icon" aria-hidden="true">
            <BookOpen size={18} />
          </span>
          <span>
            <span className="brand-name">Guidely</span>
            <span className="brand-tagline">Internal Knowledge Assistant</span>
          </span>
        </div>

        <nav className="nav" aria-label="Main">
          <NavLink to="/" end className="nav-link">
            Ask Guidely
          </NavLink>
          <NavLink to="/admin" className="nav-link">
            Admin
          </NavLink>
        </nav>
      </div>
    </header>
  );
}
