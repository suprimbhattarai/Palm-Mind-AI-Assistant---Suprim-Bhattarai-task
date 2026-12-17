import {
  LayoutDashboard,
  Files,
  MessageSquare,
  CalendarDays,
  Brain,
} from "lucide-react";

const navigation = [
  { name: "Dashboard", icon: LayoutDashboard },
  { name: "Documents", icon: Files },
  { name: "AI Assistant", icon: MessageSquare },
  { name: "Bookings", icon: CalendarDays },
];

export default function Sidebar({ activePage, setActivePage }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-icon">
          <Brain size={21} />
        </div>

        <div>
          <h2>Palm Mind</h2>
          <span>AI ASSISTANT</span>
        </div>
      </div>

      <div className="nav-label">WORKSPACE</div>

      <nav className="navigation">
        {navigation.map(({ name, icon: Icon }) => (
          <button
            key={name}
            onClick={() => setActivePage(name)}
            className={`nav-item ${activePage === name ? "active" : ""}`}
          >
            <Icon size={18} />
            <span>{name}</span>
          </button>
        ))}
      </nav>

      <div className="sidebar-bottom">
        <div className="sidebar-footer">
          <div className="avatar">PM</div>
          <div>
            <strong>Palm Mind</strong>
          </div>
        </div>
      </div>
    </aside>
  );
}
