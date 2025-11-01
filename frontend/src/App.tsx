import { useState } from "react";
import Home from "./pages/Home";
import Dashboard from "./pages/Dashboard";
import StreamlitTab from "./pages/StreamlitTab";
import About from "./pages/About";

type Tab = "Home" | "Dashboard" | "Streamlit" | "About";

export default function App() {
  const [tab, setTab] = useState<Tab>("Home");

  return (
    <div style={{ fontFamily: "system-ui, -apple-system, sans-serif", minHeight: "100vh" }}>
      <nav style={{ 
        display: "flex", 
        gap: 8, 
        padding: "16px 24px", 
        borderBottom: "2px solid #e5e7eb",
        background: "#ffffff",
        boxShadow: "0 1px 3px rgba(0,0,0,0.1)"
      }}>
        {(["Home", "Dashboard", "Streamlit", "About"] as Tab[]).map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            style={{
              padding: "10px 20px",
              borderRadius: 6,
              border: "none",
              background: t === tab ? "#3b82f6" : "transparent",
              color: t === tab ? "white" : "#374151",
              cursor: "pointer",
              fontWeight: t === tab ? 600 : 400,
              transition: "all 0.2s",
            }}
            onMouseEnter={(e) => {
              if (t !== tab) {
                e.currentTarget.style.background = "#f3f4f6";
              }
            }}
            onMouseLeave={(e) => {
              if (t !== tab) {
                e.currentTarget.style.background = "transparent";
              }
            }}
          >
            {t}
          </button>
        ))}
      </nav>
      <main style={{ padding: 24, maxWidth: "1400px", margin: "0 auto" }}>
        {tab === "Home" && <Home />}
        {tab === "Dashboard" && <Dashboard />}
        {tab === "Streamlit" && <StreamlitTab />}
        {tab === "About" && <About />}
      </main>
    </div>
  );
}
