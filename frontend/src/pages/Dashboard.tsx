import "../styles/dashboard.css";
import { useEffect, useState } from "react";
import { useDispatch } from "react-redux";
import InteractionForm from "../components/InteractionForm";
import ChatPanel from "../components/ChatPanel";
import { setInteraction } from "../redux/interactionSlice";
import api from "../api/api";

export default function Dashboard() {
  const dispatch = useDispatch();
  const [backendHealthy, setBackendHealthy] = useState<boolean | null>(null);

  const fetchLatestInteraction = async () => {
    try {
      const res = await api.get("/interactions/latest");
      if (res.data) {
        dispatch(setInteraction(res.data));
      }
      setBackendHealthy(true);
    } catch (err) {
      console.warn("Could not fetch latest interaction:", err);
      setBackendHealthy(false);
    }
  };

  useEffect(() => {
    fetchLatestInteraction();
  }, []);

  return (
    <div className="dashboard-container">
      {/* Top Application Header */}
      <header className="dashboard-header">
        <div className="header-brand">
          <div className="brand-icon">⚕️</div>
          <div>
            <h1 className="brand-title">AI CRM • Healthcare Professional Interactions</h1>
            <p className="brand-subtitle">Natural Language Logging, AI Search, Strategic Follow-ups & Email Automation</p>
          </div>
        </div>

        <div className="header-meta">
          <div className={`status-pill ${backendHealthy === true ? "online" : backendHealthy === false ? "offline" : "checking"}`}>
            <span className="status-dot"></span>
            {backendHealthy === true ? "Agent & DB Online" : backendHealthy === false ? "Connecting..." : "Checking Status"}
          </div>
          <button
            type="button"
            className="refresh-btn"
            onClick={fetchLatestInteraction}
            title="Reload Latest Interaction"
          >
            ↻ Sync
          </button>
        </div>
      </header>

      {/* Main Split Layout */}
      <main className="dashboard-content">
        <section className="form-column" aria-label="Interaction Form">
          <InteractionForm />
        </section>

        <section className="chat-column" aria-label="AI Chat Panel">
          <ChatPanel />
        </section>
      </main>
    </div>
  );
}