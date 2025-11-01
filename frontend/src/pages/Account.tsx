import { useState } from "react";
import { useAuth } from "../contexts/AuthContext";

export default function Account() {
  const { currentUser, logout, dbUser } = useAuth();
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleLogout() {
    try {
      setError("");
      setLoading(true);
      await logout();
    } catch (err: any) {
      setError(err.message || "Failed to log out");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ maxWidth: "700px", margin: "0 auto" }}>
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
          Account
        </h1>
        <p style={{ 
          fontSize: "1.125rem",
          opacity: 0.95
        }}>
          Manage your Imperium account
        </p>
      </div>

      {error && (
        <div
          style={{
            padding: "16px 20px",
            background: "#fef2f2",
            border: "1px solid #fecaca",
            borderRadius: 12,
            color: "#dc2626",
            marginBottom: 24,
            fontSize: "0.9375rem"
          }}
        >
          {error}
        </div>
      )}

      {currentUser && (
        <div
          style={{
            padding: "32px",
            background: "rgba(255, 255, 255, 0.9)",
            backdropFilter: "blur(10px)",
            borderRadius: 16,
            border: "1px solid rgba(59, 130, 246, 0.1)",
            marginBottom: 24,
            boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)"
          }}
        >
          <h2 style={{ 
            fontSize: "1.5rem", 
            marginBottom: 24, 
            color: "#111827",
            fontWeight: 600
          }}>
            User Information
          </h2>
          <div style={{ marginBottom: 16 }}>
            <div style={{ 
              fontWeight: 600, 
              color: "#374151",
              marginBottom: 6,
              fontSize: "0.875rem",
              textTransform: "uppercase",
              letterSpacing: "0.5px"
            }}>
              Email
            </div>
            <div style={{ 
              color: "#6b7280", 
              fontSize: "1.125rem",
              wordBreak: "break-word"
            }}>
              {currentUser.email}
            </div>
          </div>
          
          {dbUser && (
            <>
              {dbUser.full_name && (
                <div style={{ marginBottom: 16 }}>
                  <div style={{ 
                    fontWeight: 600, 
                    color: "#374151",
                    marginBottom: 6,
                    fontSize: "0.875rem",
                    textTransform: "uppercase",
                    letterSpacing: "0.5px"
                  }}>
                    Full Name
                  </div>
                  <div style={{ 
                    color: "#6b7280",
                    fontSize: "1rem"
                  }}>
                    {dbUser.full_name}
                  </div>
                </div>
              )}
              
              <div style={{ marginBottom: 16 }}>
                <div style={{ 
                  fontWeight: 600, 
                  color: "#374151",
                  marginBottom: 6,
                  fontSize: "0.875rem",
                  textTransform: "uppercase",
                  letterSpacing: "0.5px"
                }}>
                  Role
                </div>
                <div style={{ 
                  color: "#3b82f6",
                  fontSize: "1rem",
                  fontWeight: 500,
                  textTransform: "capitalize"
                }}>
                  {dbUser.role || "student"}
                </div>
              </div>
              
              {dbUser.student_id && (
                <div style={{ marginBottom: 16 }}>
                  <div style={{ 
                    fontWeight: 600, 
                    color: "#374151",
                    marginBottom: 6,
                    fontSize: "0.875rem",
                    textTransform: "uppercase",
                    letterSpacing: "0.5px"
                  }}>
                    Student ID
                  </div>
                  <div style={{ 
                    color: "#6b7280",
                    fontSize: "1rem"
                  }}>
                    {dbUser.student_id}
                  </div>
                </div>
              )}
            </>
          )}
          
          <div style={{ marginBottom: 16 }}>
            <div style={{ 
              fontWeight: 600, 
              color: "#374151",
              marginBottom: 6,
              fontSize: "0.875rem",
              textTransform: "uppercase",
              letterSpacing: "0.5px"
            }}>
              Firebase UID
            </div>
            <div style={{ 
              color: "#6b7280", 
              fontSize: "0.875rem", 
              fontFamily: "monospace",
              background: "#f9fafb",
              padding: "8px 12px",
              borderRadius: 8,
              wordBreak: "break-all"
            }}>
              {currentUser.uid}
            </div>
          </div>
          
          <div>
            <div style={{ 
              fontWeight: 600, 
              color: "#374151",
              marginBottom: 6,
              fontSize: "0.875rem",
              textTransform: "uppercase",
              letterSpacing: "0.5px"
            }}>
              Account Created
            </div>
            <div style={{ 
              color: "#6b7280",
              fontSize: "1rem"
            }}>
              {currentUser.metadata.creationTime
                ? new Date(currentUser.metadata.creationTime).toLocaleDateString('en-US', {
                    year: 'numeric',
                    month: 'long',
                    day: 'numeric'
                  })
                : "N/A"}
            </div>
          </div>
          
          {dbUser && dbUser.last_login_at && (
            <div style={{ marginTop: 16 }}>
              <div style={{ 
                fontWeight: 600, 
                color: "#374151",
                marginBottom: 6,
                fontSize: "0.875rem",
                textTransform: "uppercase",
                letterSpacing: "0.5px"
              }}>
                Last Login
              </div>
              <div style={{ 
                color: "#6b7280",
                fontSize: "1rem"
              }}>
                {new Date(dbUser.last_login_at).toLocaleString('en-US')}
              </div>
            </div>
          )}
        </div>
      )}

      <div
        style={{
          padding: "32px",
          background: "rgba(255, 255, 255, 0.9)",
          backdropFilter: "blur(10px)",
          borderRadius: 16,
          border: "1px solid rgba(59, 130, 246, 0.1)",
          boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)"
        }}
      >
        <h2 style={{ 
          fontSize: "1.5rem", 
          marginBottom: 20, 
          color: "#111827",
          fontWeight: 600
        }}>
          Account Actions
        </h2>
        <button
          onClick={handleLogout}
          disabled={loading}
          style={{
            padding: "14px 28px",
            background: loading 
              ? "#9ca3af" 
              : "linear-gradient(135deg, #dc2626 0%, #b91c1c 100%)",
            color: "white",
            border: "none",
            borderRadius: 12,
            fontSize: "1rem",
            fontWeight: 600,
            cursor: loading ? "not-allowed" : "pointer",
            boxShadow: loading 
              ? "none" 
              : "0 4px 6px -1px rgba(220, 38, 38, 0.3)",
            transition: "all 0.2s ease"
          }}
          onMouseEnter={(e) => {
            if (!loading) {
              e.currentTarget.style.transform = "translateY(-2px)";
              e.currentTarget.style.boxShadow = "0 6px 8px -1px rgba(220, 38, 38, 0.4)";
            }
          }}
          onMouseLeave={(e) => {
            if (!loading) {
              e.currentTarget.style.transform = "translateY(0)";
              e.currentTarget.style.boxShadow = "0 4px 6px -1px rgba(220, 38, 38, 0.3)";
            }
          }}
        >
          {loading ? "Logging out..." : "Log Out"}
        </button>
      </div>
    </div>
  );
}
