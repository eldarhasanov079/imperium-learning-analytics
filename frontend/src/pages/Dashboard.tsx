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
      <div style={{
        background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)",
        borderRadius: 16,
        padding: "32px 40px",
        marginBottom: 32,
        color: "white",
        boxShadow: "0 10px 15px -3px rgba(59, 130, 246, 0.3)"
      }}>
        <h1 style={{ 
          fontSize: "2.5rem", 
          marginBottom: "8px", 
          fontWeight: 700,
          lineHeight: 1.2
        }}>
          Dashboard
        </h1>
        <p style={{ 
          fontSize: "1.125rem",
          opacity: 0.95
        }}>
          Monitor your learning analytics and engagement metrics
        </p>
      </div>
      
      <div style={{ 
        padding: "32px", 
        background: "rgba(255, 255, 255, 0.9)",
        backdropFilter: "blur(10px)",
        borderRadius: 16,
        border: "1px solid rgba(59, 130, 246, 0.1)",
        marginBottom: 24,
        boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)"
      }}>
        <h2 style={{ 
          marginBottom: 20, 
          color: "#111827",
          fontSize: "1.5rem",
          fontWeight: 600
        }}>
          API Health Check
        </h2>
        {loading && (
          <div style={{ 
            padding: 20, 
            background: "#f9fafb",
            borderRadius: 12,
            textAlign: "center",
            color: "#6b7280"
          }}>
            Checking API status...
          </div>
        )}
        {error && (
          <div style={{ 
            color: "#dc2626", 
            padding: 16, 
            background: "#fef2f2", 
            borderRadius: 12,
            border: "1px solid #fecaca",
            fontSize: "0.9375rem"
          }}>
            <strong>Error:</strong> {error}
          </div>
        )}
        {health && (
          <pre style={{ 
            background: "#f9fafb", 
            padding: 20, 
            borderRadius: 12,
            border: "1px solid #e5e7eb",
            overflow: "auto",
            fontSize: "0.875rem",
            lineHeight: 1.6,
            fontFamily: "monospace"
          }}>
            {JSON.stringify(health, null, 2)}
          </pre>
        )}
      </div>

      <div style={{ 
        padding: "32px", 
        background: "rgba(255, 255, 255, 0.9)",
        backdropFilter: "blur(10px)",
        borderRadius: 16,
        border: "1px solid rgba(59, 130, 246, 0.1)",
        boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)"
      }}>
        <h2 style={{ 
          marginBottom: 16, 
          color: "#111827",
          fontSize: "1.5rem",
          fontWeight: 600
        }}>
          Quick Stats
        </h2>
        <p style={{ 
          color: "#6b7280",
          fontSize: "1rem",
          lineHeight: 1.6
        }}>
          Engagement metrics and analytics will be displayed here.
        </p>
      </div>
    </div>
  );
}
