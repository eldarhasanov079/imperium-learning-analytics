import { useEffect, useState } from "react";
import * as api from "../lib/api";

export default function Dashboard() {
  const [health, setHealth] = useState<{ status?: string } | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .getHealth()
      .then((data) => {
        setHealth(data);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  return (
    <div>
      <h1 style={{ fontSize: "2rem", marginBottom: "24px", color: "#111827" }}>
        Dashboard
      </h1>
      
      <div style={{ 
        padding: "24px", 
        background: "#f9fafb", 
        borderRadius: 8,
        border: "1px solid #e5e7eb",
        marginBottom: "24px"
      }}>
        <h2 style={{ marginBottom: "16px", color: "#374151" }}>API Health Check</h2>
        {loading && <p style={{ color: "#6b7280" }}>Checking API status...</p>}
        {error && (
          <div style={{ color: "#dc2626", padding: "12px", background: "#fef2f2", borderRadius: 6 }}>
            Error: {error}
          </div>
        )}
        {health && (
          <pre style={{ 
            background: "#ffffff", 
            padding: "16px", 
            borderRadius: 6,
            border: "1px solid #e5e7eb",
            overflow: "auto",
            fontSize: "0.875rem"
          }}>
            {JSON.stringify(health, null, 2)}
          </pre>
        )}
      </div>

      <div style={{ 
        padding: "24px", 
        background: "#f9fafb", 
        borderRadius: 8,
        border: "1px solid #e5e7eb"
      }}>
        <h2 style={{ marginBottom: "16px", color: "#374151" }}>Quick Stats</h2>
        <p style={{ color: "#6b7280" }}>Engagement metrics and analytics will be displayed here.</p>
      </div>
    </div>
  );
}
