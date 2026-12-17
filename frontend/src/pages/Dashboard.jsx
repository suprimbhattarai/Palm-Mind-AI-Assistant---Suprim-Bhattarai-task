import { useEffect, useState } from "react";

import {
  Files,
  Database,
  MessageSquare,
  CalendarCheck,
  ArrowUpRight,
  Upload,
  Plus,
  Bot,
} from "lucide-react";

import StatCard from "../components/ui/StatCard";
import { getDashboardStats } from "../services/api";

export default function Dashboard({ setActivePage }) {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let isMounted = true;

    const fetchStats = async () => {
      try {
        const data = await getDashboardStats();

        if (isMounted) {
          setStats(data);
          setError("");
        }
      } catch (err) {
        console.error("Dashboard statistics error:", err);

        if (isMounted) {
          setError("Unable to load dashboard statistics.");
        }
      } finally {
        if (isMounted) {
          setLoading(false);
        }
      }
    };

    fetchStats();

    return () => {
      isMounted = false;
    };
  }, []);

  const services = stats?.services ? Object.entries(stats.services) : [];

  return (
    <div className="page-content">
      <div className="welcome-section">
        <div>
          <span className="eyebrow">OVERVIEW</span>
          <h1>Welcome back.</h1>
          <p>Manage your documents and interact with your AI assistant.</p>
        </div>

        <button
          className="primary-button"
          onClick={() => setActivePage("Documents")}
        >
          <Plus size={17} />
          Upload document
        </button>
      </div>

      {error && <p className="error-message">{error}</p>}

      <div className="stats-grid">
        <StatCard
          title="Documents"
          value={loading ? "..." : (stats?.documents ?? "--")}
          description="Uploaded documents"
          icon={Files}
        />

        <StatCard
          title="Vector Storage"
          value="Qdrant"
          description={stats?.services?.Qdrant || "Checking connection..."}
          icon={Database}
        />

        <StatCard
          title="Conversations"
          value={loading ? "..." : (stats?.conversations ?? "--")}
          description="Active Redis sessions"
          icon={MessageSquare}
        />

        <StatCard
          title="Bookings"
          value={loading ? "..." : (stats?.bookings ?? "--")}
          description="Interview bookings"
          icon={CalendarCheck}
        />
      </div>

      <div className="dashboard-grid">
        <section className="panel">
          <div className="panel-heading">
            <div>
              <h3>Get started</h3>
              <p>Explore what Palm Mind can do.</p>
            </div>
            <ArrowUpRight size={19} />
          </div>

          <button
            className="action-row"
            onClick={() => setActivePage("Documents")}
          >
            <div className="action-icon">
              <Upload size={20} />
            </div>
            <div>
              <strong>Upload your documents</strong>
              <span>Process PDF and TXT files.</span>
            </div>
            <ArrowUpRight size={17} />
          </button>

          <button
            className="action-row"
            onClick={() => setActivePage("AI Assistant")}
          >
            <div className="action-icon">
              <Bot size={20} />
            </div>
            <div>
              <strong>Talk to your AI assistant</strong>
              <span>Ask questions about your documents.</span>
            </div>
            <ArrowUpRight size={17} />
          </button>
        </section>

        <section className="panel system-panel">
          <h3>System overview</h3>
          <p>Your AI assistant infrastructure.</p>

          {services.map(([service, status]) => (
            <div className="service-row" key={service}>
              <span
                className={`status-dot ${
                  status === "Connected" || status === "Configured"
                    ? "status-online"
                    : "status-offline"
                }`}
              />

              <span>{service}</span>

              <span className="service-label">{status}</span>
            </div>
          ))}

          <p className="system-note">
            Service statuses are checked when the dashboard loads.
          </p>
        </section>
      </div>
    </div>
  );
}
