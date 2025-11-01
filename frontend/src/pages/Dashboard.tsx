import { useEffect, useState } from "react";
import * as api from "../lib/api";
import { useAuth } from "../contexts/AuthContext";

interface HealthCheck {
  status?: string;
  database?: string;
  db_error?: string;
  checks?: {
    connection?: boolean;
    users_table?: boolean;
    user_count?: number;
    db_accessible?: boolean;
    recent_logins?: number;
    errors?: string[];
  };
}

export default function Dashboard() {
  const { currentUser, dbUser } = useAuth();
  const [mainHealth, setMainHealth] = useState<HealthCheck | null>(null);
  const [dbHealth, setDbHealth] = useState<HealthCheck | null>(null);
  const [authHealth, setAuthHealth] = useState<HealthCheck | null>(null);
  const [engagementHealth, setEngagementHealth] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [errors, setErrors] = useState<Record<string, string>>({});

  useEffect(() => {
    const runHealthChecks = async () => {
      setLoading(true);
      const newErrors: Record<string, string> = {};

      // Main health check
      try {
        const health = await api.getHealth();
        setMainHealth(health);
      } catch (err: any) {
        newErrors.main = err.message;
        setMainHealth(null);
      }

      // Database health check
      try {
        const db = await api.checkDatabase();
        setDbHealth(db);
      } catch (err: any) {
        newErrors.db = err.message;
        setDbHealth(null);
      }

      // Auth health check
      try {
        const auth = await api.checkAuth();
        setAuthHealth(auth);
      } catch (err: any) {
        newErrors.auth = err.message;
        setAuthHealth(null);
      }

      // Engagement endpoint check
      try {
        const engagement = await api.checkEngagement();
        setEngagementHealth(engagement);
      } catch (err: any) {
        newErrors.engagement = err.message;
        setEngagementHealth(null);
      }

      setErrors(newErrors);
      setLoading(false);
    };

    runHealthChecks();
  }, []);

  const HealthCard = ({ 
    title, 
    data, 
    error 
  }: { 
    title: string; 
    data: HealthCheck | null; 
    error?: string;
  }) => (
    <div style={{ 
      padding: "24px", 
      background: "rgba(255, 255, 255, 0.9)",
      backdropFilter: "blur(10px)",
      borderRadius: 12,
      border: "1px solid rgba(59, 130, 246, 0.1)",
      marginBottom: 16,
      boxShadow: "0 2px 4px rgba(0, 0, 0, 0.05)"
    }}>
      <h3 style={{ 
        marginBottom: 16, 
        color: "#111827",
        fontSize: "1.125rem",
        fontWeight: 600,
        display: "flex",
        alignItems: "center",
        gap: 8
      }}>
        <span style={{
          width: 12,
          height: 12,
          borderRadius: "50%",
          background: error 
            ? "#dc2626" 
            : data?.status === "ok" 
              ? "#10b981" 
              : "#f59e0b"
        }} />
        {title}
      </h3>
      
      {error ? (
        <div style={{ 
          color: "#dc2626", 
          padding: 12, 
          background: "#fef2f2", 
          borderRadius: 8,
          border: "1px solid #fecaca",
          fontSize: "0.875rem"
        }}>
          <strong>Error:</strong> {error}
        </div>
      ) : data ? (
        <pre style={{ 
          background: "#f9fafb", 
          padding: 16, 
          borderRadius: 8,
          border: "1px solid #e5e7eb",
          overflow: "auto",
          fontSize: "0.8125rem",
          lineHeight: 1.5,
          fontFamily: "monospace",
          margin: 0
        }}>
          {JSON.stringify(data, null, 2)}
        </pre>
      ) : (
        <div style={{ color: "#6b7280", fontSize: "0.875rem" }}>
          No data available
        </div>
      )}
    </div>
  );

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
          Monitor your learning analytics and system health
        </p>
      </div>

      {/* Current User Info */}
      {currentUser && (
        <div style={{ 
          padding: "24px", 
          background: "rgba(255, 255, 255, 0.9)",
          backdropFilter: "blur(10px)",
          borderRadius: 12,
          border: "1px solid rgba(59, 130, 246, 0.1)",
          marginBottom: 24,
          boxShadow: "0 2px 4px rgba(0, 0, 0, 0.05)"
        }}>
          <h2 style={{ 
            marginBottom: 12, 
            color: "#111827",
            fontSize: "1.25rem",
            fontWeight: 600
          }}>
            Your Account Status
          </h2>
          <div style={{ 
            display: "grid", 
            gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
            gap: 16,
            fontSize: "0.875rem"
          }}>
            <div>
              <div style={{ color: "#6b7280", marginBottom: 4 }}>Firebase UID</div>
              <div style={{ color: "#111827", fontWeight: 500, fontFamily: "monospace", fontSize: "0.75rem" }}>
                {currentUser.uid}
              </div>
            </div>
            <div>
              <div style={{ color: "#6b7280", marginBottom: 4 }}>Email</div>
              <div style={{ color: "#111827", fontWeight: 500 }}>{currentUser.email}</div>
            </div>
            <div>
              <div style={{ color: "#6b7280", marginBottom: 4 }}>Database User</div>
              <div style={{ color: dbUser ? "#10b981" : "#dc2626", fontWeight: 500 }}>
                {dbUser ? `✓ Synced (ID: ${dbUser.id})` : "✗ Not synced"}
              </div>
            </div>
            {dbUser && (
              <div>
                <div style={{ color: "#6b7280", marginBottom: 4 }}>Last Login</div>
                <div style={{ color: "#111827", fontWeight: 500 }}>
                  {dbUser.last_login_at 
                    ? new Date(dbUser.last_login_at).toLocaleString() 
                    : "Never"}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
      
      {/* Health Checks Section */}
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
          marginBottom: 24, 
          color: "#111827",
          fontSize: "1.5rem",
          fontWeight: 600
        }}>
          System Health Checks
        </h2>
        
        {loading && (
          <div style={{ 
            padding: 20, 
            background: "#f9fafb",
            borderRadius: 12,
            textAlign: "center",
            color: "#6b7280",
            marginBottom: 16
          }}>
            Running health checks...
          </div>
        )}

        <HealthCard 
          title="Main API Health" 
          data={mainHealth} 
          error={errors.main}
        />
        
        <HealthCard 
          title="Database Health" 
          data={dbHealth} 
          error={errors.db}
        />
        
        <HealthCard 
          title="Authentication Health" 
          data={authHealth} 
          error={errors.auth}
        />
        
        <HealthCard 
          title="Engagement API" 
          data={engagementHealth} 
          error={errors.engagement}
        />
      </div>

      {/* Stats Section */}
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
        <div style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
          gap: 16
        }}>
          <div style={{
            padding: 20,
            background: "#f9fafb",
            borderRadius: 8,
            border: "1px solid #e5e7eb"
          }}>
            <div style={{ color: "#6b7280", fontSize: "0.875rem", marginBottom: 4 }}>Total Users</div>
            <div style={{ color: "#111827", fontSize: "1.5rem", fontWeight: 600 }}>
              {dbHealth?.checks?.user_count ?? "—"}
            </div>
          </div>
          <div style={{
            padding: 20,
            background: "#f9fafb",
            borderRadius: 8,
            border: "1px solid #e5e7eb"
          }}>
            <div style={{ color: "#6b7280", fontSize: "0.875rem", marginBottom: 4 }}>Recent Logins (1h)</div>
            <div style={{ color: "#111827", fontSize: "1.5rem", fontWeight: 600 }}>
              {authHealth?.checks?.recent_logins ?? "—"}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
