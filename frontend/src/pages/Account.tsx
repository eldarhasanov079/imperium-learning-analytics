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
    <div>
      <div style={{
        background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)",
        borderRadius: "20px",
        padding: "48px 40px",
        marginBottom: "40px",
        color: "white",
      }}>
        <h1 style={{ 
          fontSize: "2.5rem", 
          marginBottom: "8px",
          fontWeight: 700,
          lineHeight: 1.2
        }}>
          Your Profile
        </h1>
        <p style={{ 
          fontSize: "1.125rem",
          opacity: 0.95
        }}>
          Manage your Imperium account
        </p>
      </div>

      {error && (
        <div style={{
          padding: "16px 20px",
          background: "#fef2f2",
          border: "1px solid #fecaca",
          borderRadius: "12px",
          color: "#dc2626",
          marginBottom: 24,
          fontSize: "0.9375rem"
        }}>
          {error}
        </div>
      )}

      {currentUser && (
        <div style={{ 
          display: "grid", 
          gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))", 
          gap: 24,
          marginBottom: 24
        }}>
          {/* Basic Info Tile */}
          <div style={{
            padding: "32px",
            background: "#ffffff",
            borderRadius: "16px",
            border: "1px solid #e5e7eb",
            boxShadow: "0 1px 3px 0 rgba(0, 0, 0, 0.1)"
          }}>
            <div style={{
              fontSize: "32px",
              marginBottom: "16px"
            }}>
              👤
            </div>
            <h2 style={{
              fontSize: "1.125rem",
              fontWeight: 600,
              color: "#111827",
              marginBottom: 20
            }}>
              Basic Information
            </h2>
            <div style={{ marginBottom: 16 }}>
              <div style={{
                fontSize: "0.875rem",
                color: "#6b7280",
                marginBottom: 6
              }}>
                Email
              </div>
              <div style={{
                fontSize: "1rem",
                color: "#111827",
                wordBreak: "break-word"
              }}>
                {currentUser.email}
              </div>
            </div>
            {dbUser?.full_name && (
              <div>
                <div style={{
                  fontSize: "0.875rem",
                  color: "#6b7280",
                  marginBottom: 6
                }}>
                  Full Name
                </div>
                <div style={{
                  fontSize: "1rem",
                  color: "#111827"
                }}>
                  {dbUser.full_name}
                </div>
              </div>
            )}
          </div>

          {/* Academic Info Tile */}
          {dbUser && (
            <div style={{
              padding: "32px",
              background: "#ffffff",
              borderRadius: "16px",
              border: "1px solid #e5e7eb",
              boxShadow: "0 1px 3px 0 rgba(0, 0, 0, 0.1)"
            }}>
              <div style={{
                fontSize: "32px",
                marginBottom: "16px"
              }}>
                🎓
              </div>
              <h2 style={{
                fontSize: "1.125rem",
                fontWeight: 600,
                color: "#111827",
                marginBottom: 20
              }}>
                Academic Information
              </h2>
              <div style={{ marginBottom: 16 }}>
                <div style={{
                  fontSize: "0.875rem",
                  color: "#6b7280",
                  marginBottom: 6
                }}>
                  Role
                </div>
                <div style={{
                  fontSize: "1rem",
                  color: "#3b82f6",
                  fontWeight: 500,
                  textTransform: "capitalize"
                }}>
                  {dbUser.role || "student"}
                </div>
              </div>
              <div>
                <div style={{
                  fontSize: "0.875rem",
                  color: "#6b7280",
                  marginBottom: 6
                }}>
                  Student ID
                </div>
                {dbUser.student_id ? (
                  <div style={{
                    fontSize: "1rem",
                    color: "#111827",
                    fontFamily: "monospace",
                    fontWeight: 500
                  }}>
                    {dbUser.student_id}
                  </div>
                ) : (
                  <div style={{
                    fontSize: "0.875rem",
                    color: "#f59e0b",
                    fontStyle: "italic"
                  }}>
                    Not assigned yet
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Account Details Tile */}
          <div style={{
            padding: "32px",
            background: "#ffffff",
            borderRadius: "16px",
            border: "1px solid #e5e7eb",
            boxShadow: "0 1px 3px 0 rgba(0, 0, 0, 0.1)"
          }}>
            <div style={{
              fontSize: "32px",
              marginBottom: "16px"
            }}>
              📅
            </div>
            <h2 style={{
              fontSize: "1.125rem",
              fontWeight: 600,
              color: "#111827",
              marginBottom: 20
            }}>
              Account Details
            </h2>
            <div style={{ marginBottom: 16 }}>
              <div style={{
                fontSize: "0.875rem",
                color: "#6b7280",
                marginBottom: 6
              }}>
                Account Created
              </div>
              <div style={{
                fontSize: "0.9375rem",
                color: "#111827"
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
            {dbUser?.last_login_at && (
              <div>
                <div style={{
                  fontSize: "0.875rem",
                  color: "#6b7280",
                  marginBottom: 6
                }}>
                  Last Login
                </div>
                <div style={{
                  fontSize: "0.9375rem",
                  color: "#111827"
                }}>
                  {new Date(dbUser.last_login_at).toLocaleString('en-US')}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Firebase UID Tile */}
      {currentUser && (
        <div style={{
          padding: "32px",
          background: "#ffffff",
          borderRadius: "16px",
          border: "1px solid #e5e7eb",
          boxShadow: "0 1px 3px 0 rgba(0, 0, 0, 0.1)",
          marginBottom: 24
        }}>
          <h2 style={{
            fontSize: "1.125rem",
            fontWeight: 600,
            color: "#111827",
            marginBottom: 12
          }}>
            Firebase UID
          </h2>
          <div style={{
            color: "#6b7280",
            fontSize: "0.875rem",
            fontFamily: "monospace",
            background: "#f9fafb",
            padding: "12px 16px",
            borderRadius: "8px",
            wordBreak: "break-all"
          }}>
            {currentUser.uid}
          </div>
        </div>
      )}

      {/* Logout Action */}
      <div style={{
        padding: "32px",
        background: "#ffffff",
        borderRadius: "16px",
        border: "1px solid #e5e7eb",
        boxShadow: "0 1px 3px 0 rgba(0, 0, 0, 0.1)"
      }}>
        <h2 style={{
          fontSize: "1.125rem",
          fontWeight: 600,
          color: "#111827",
          marginBottom: 20
        }}>
          Account Actions
        </h2>
        <button
          onClick={handleLogout}
          disabled={loading}
          style={{
            padding: "14px 28px",
            background: loading ? "#9ca3af" : "#dc2626",
            color: "white",
            border: "none",
            borderRadius: "12px",
            fontSize: "1rem",
            fontWeight: 600,
            cursor: loading ? "not-allowed" : "pointer",
            boxShadow: loading ? "none" : "0 1px 2px 0 rgba(0, 0, 0, 0.05)",
            transition: "all 0.2s ease"
          }}
          onMouseEnter={(e) => {
            if (!loading) {
              e.currentTarget.style.background = "#b91c1c";
            }
          }}
          onMouseLeave={(e) => {
            if (!loading) {
              e.currentTarget.style.background = "#dc2626";
            }
          }}
        >
          {loading ? "Logging out..." : "Log Out"}
        </button>
      </div>
    </div>
  );
}