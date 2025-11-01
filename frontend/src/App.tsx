import { useState, useEffect } from "react";
import { useAuth } from "./contexts/AuthContext";
import Home from "./pages/Home";
import Dashboard from "./pages/Dashboard";
import StreamlitTab from "./pages/StreamlitTab";
import About from "./pages/About";
import Login from "./pages/Login";
import SignUp from "./pages/SignUp";
import Account from "./pages/Account";

type Tab = "Home" | "Dashboard" | "Streamlit" | "About" | "Login" | "SignUp" | "Account";

export default function App() {
  const { currentUser } = useAuth();
  const [tab, setTab] = useState<Tab>(currentUser ? "Home" : "Login");

  // Update tab when auth state changes
  useEffect(() => {
    if (currentUser && (tab === "Login" || tab === "SignUp")) {
      setTab("Home");
    }
    if (!currentUser && tab !== "Login" && tab !== "SignUp") {
      setTab("Login");
    }
  }, [currentUser]);

  // Listen for navigation events from Login/SignUp pages
  useEffect(() => {
    const handleNavigate = (e: any) => {
      setTab(e.detail as Tab);
    };
    window.addEventListener("navigate", handleNavigate);
    return () => window.removeEventListener("navigate", handleNavigate);
  }, []);

  // Determine which tabs to show
  const authenticatedTabs: Tab[] = ["Home", "Dashboard", "Streamlit", "About", "Account"];
  const unauthenticatedTabs: Tab[] = ["Login", "SignUp"];
  
  const availableTabs = currentUser ? authenticatedTabs : unauthenticatedTabs;

  return (
    <div style={{ 
      fontFamily: "system-ui, -apple-system, sans-serif", 
      minHeight: "100vh",
      background: "linear-gradient(135deg, #f5f7fa 0%, #e8ecf1 100%)"
    }}>
      <nav style={{ 
        display: "flex", 
        gap: 16, 
        padding: "20px 32px", 
        borderBottom: "2px solid rgba(59, 130, 246, 0.1)",
        background: "rgba(255, 255, 255, 0.95)",
        backdropFilter: "blur(10px)",
        boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)",
        justifyContent: "space-between",
        alignItems: "center",
        position: "sticky",
        top: 0,
        zIndex: 100
      }}>
        <div style={{ display: "flex", alignItems: "center", gap: 24 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <div style={{
              width: 40,
              height: 40,
              borderRadius: 10,
              background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              color: "white",
              fontSize: "1.5rem",
              fontWeight: 700,
              boxShadow: "0 4px 6px -1px rgba(59, 130, 246, 0.3)"
            }}>
              SC
            </div>
            <div>
              <div style={{ 
                fontWeight: 700, 
                fontSize: "1.25rem",
                color: "#111827",
                lineHeight: 1.2
              }}>
                StudyCoach
              </div>
              <div style={{ 
                fontSize: "0.75rem",
                color: "#6b7280",
                fontWeight: 500,
                fontStyle: "italic"
              }}>
                First aid for consistency
              </div>
            </div>
          </div>
          <div style={{ 
            width: 1, 
            height: 32, 
            background: "#e5e7eb" 
          }} />
          <div style={{ display: "flex", gap: 4 }}>
            {availableTabs.map((t) => (
              <button
                key={t}
                onClick={() => setTab(t)}
                style={{
                  padding: "10px 20px",
                  borderRadius: 8,
                  border: "none",
                  background: t === tab 
                    ? "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)" 
                    : "transparent",
                  color: t === tab ? "white" : "#374151",
                  cursor: "pointer",
                  fontWeight: t === tab ? 600 : 500,
                  fontSize: "0.9375rem",
                  transition: "all 0.2s ease",
                  boxShadow: t === tab ? "0 4px 6px -1px rgba(59, 130, 246, 0.3)" : "none",
                }}
                onMouseEnter={(e) => {
                  if (t !== tab) {
                    e.currentTarget.style.background = "#f3f4f6";
                    e.currentTarget.style.color = "#111827";
                  }
                }}
                onMouseLeave={(e) => {
                  if (t !== tab) {
                    e.currentTarget.style.background = "transparent";
                    e.currentTarget.style.color = "#374151";
                  }
                }}
              >
                {t}
              </button>
            ))}
          </div>
        </div>
        {currentUser && (
          <div style={{ 
            display: "flex",
            alignItems: "center",
            gap: 12,
            padding: "8px 16px",
            background: "#f9fafb",
            borderRadius: 8,
            border: "1px solid #e5e7eb"
          }}>
            <div style={{ 
              width: 32,
              height: 32,
              borderRadius: "50%",
              background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              color: "white",
              fontWeight: 600,
              fontSize: "0.875rem"
            }}>
              {currentUser.email?.charAt(0).toUpperCase() || "U"}
            </div>
            <div style={{ 
              color: "#374151", 
              fontSize: "0.875rem",
              fontWeight: 500,
              maxWidth: "200px",
              overflow: "hidden",
              textOverflow: "ellipsis",
              whiteSpace: "nowrap"
            }}>
              {currentUser.email}
            </div>
          </div>
        )}
      </nav>
      <main style={{ 
        padding: tab === "Streamlit" ? 0 : 32, 
        maxWidth: tab === "Streamlit" ? "100%" : "1400px", 
        margin: "0 auto",
        minHeight: "calc(100vh - 100px)"
      }}>
        {tab === "Home" && <Home />}
        {tab === "Dashboard" && <Dashboard />}
        {tab === "Streamlit" && <StreamlitTab />}
        {tab === "About" && <About />}
        {tab === "Login" && <Login />}
        {tab === "SignUp" && <SignUp />}
        {tab === "Account" && <Account />}
      </main>
    </div>
  );
}
