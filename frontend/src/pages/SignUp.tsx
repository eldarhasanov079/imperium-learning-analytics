import { useState, useEffect, FormEvent } from "react";
import { useAuth } from "../contexts/AuthContext";

export default function SignUp() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [showForm, setShowForm] = useState(false);
  const { signup } = useAuth();

  // Show form animation
  useEffect(() => {
    setTimeout(() => setShowForm(true), 100);
  }, []);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();

    if (password !== confirmPassword) {
      return setError("Passwords do not match");
    }

    if (password.length < 6) {
      return setError("Password must be at least 6 characters");
    }

    try {
      setError("");
      setLoading(true);
      await signup(email, password);
    } catch (err: any) {
      setError(err.message || "Failed to create an account");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{
      minHeight: "calc(100vh - 120px)",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      position: "relative",
      overflow: "hidden",
      padding: "40px 20px"
    }}>
      {/* Animated gradient circles */}
      <div style={{
        position: "absolute",
        width: "800px",
        height: "800px",
        borderRadius: "50%",
        background: "radial-gradient(circle, rgba(59, 130, 246, 0.08) 0%, transparent 70%)",
        top: "-300px",
        left: "-200px",
        animation: "float 20s ease-in-out infinite"
      }} />
      <div style={{
        position: "absolute",
        width: "600px",
        height: "600px",
        borderRadius: "50%",
        background: "radial-gradient(circle, rgba(59, 130, 246, 0.06) 0%, transparent 70%)",
        bottom: "-200px",
        right: "-150px",
        animation: "float 25s ease-in-out infinite reverse"
      }} />
      
      <div style={{ 
        position: "relative", 
        zIndex: 1, 
        width: "100%", 
        maxWidth: "520px" 
      }}>
        {/* Hero section */}
        <div style={{ marginBottom: "48px", textAlign: "center" }}>
          <div style={{
            fontSize: "64px",
            fontWeight: 700,
            color: "#111827",
            marginBottom: "16px",
            lineHeight: 1,
            letterSpacing: "-2px"
          }}>
            Get Started
          </div>
          <div style={{
            fontSize: "18px",
            color: "#6b7280",
            letterSpacing: "-0.2px"
          }}>
            Create your Imperium account
          </div>
        </div>
        
        {/* SignUp form */}
        <div style={{
          padding: "48px",
          background: "#ffffff",
          borderRadius: "24px",
          border: "1px solid #e5e7eb",
          boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)",
          opacity: showForm ? 1 : 0,
          transform: showForm ? "translateY(0)" : "translateY(10px)",
          transition: "all 0.4s ease"
        }}>
          {error && (
            <div style={{
              padding: "12px 16px",
              background: "#fef2f2",
              border: "1px solid #fecaca",
              borderRadius: "12px",
              color: "#dc2626",
              marginBottom: "24px",
              fontSize: "14px"
            }}>
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit}>
            <div style={{ marginBottom: "20px" }}>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                placeholder="Email"
                style={{
                  width: "100%",
                  padding: "14px 18px",
                  border: "1px solid #e5e7eb",
                  borderRadius: "12px",
                  fontSize: "16px",
                  boxSizing: "border-box",
                  transition: "all 0.2s ease",
                  fontFamily: "inherit",
                  background: "#ffffff"
                }}
                onFocus={(e) => {
                  e.currentTarget.style.borderColor = "#3b82f6";
                  e.currentTarget.style.outline = "none";
                  e.currentTarget.style.boxShadow = "0 0 0 3px rgba(59, 130, 246, 0.1)";
                }}
                onBlur={(e) => {
                  e.currentTarget.style.borderColor = "#e5e7eb";
                  e.currentTarget.style.boxShadow = "none";
                }}
              />
            </div>

            <div style={{ marginBottom: "20px" }}>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                placeholder="Password"
                style={{
                  width: "100%",
                  padding: "14px 18px",
                  border: "1px solid #e5e7eb",
                  borderRadius: "12px",
                  fontSize: "16px",
                  boxSizing: "border-box",
                  transition: "all 0.2s ease",
                  fontFamily: "inherit",
                  background: "#ffffff"
                }}
                onFocus={(e) => {
                  e.currentTarget.style.borderColor = "#3b82f6";
                  e.currentTarget.style.outline = "none";
                  e.currentTarget.style.boxShadow = "0 0 0 3px rgba(59, 130, 246, 0.1)";
                }}
                onBlur={(e) => {
                  e.currentTarget.style.borderColor = "#e5e7eb";
                  e.currentTarget.style.boxShadow = "none";
                }}
              />
            </div>

            <div style={{ marginBottom: "28px" }}>
              <input
                type="password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                required
                placeholder="Confirm Password"
                style={{
                  width: "100%",
                  padding: "14px 18px",
                  border: "1px solid #e5e7eb",
                  borderRadius: "12px",
                  fontSize: "16px",
                  boxSizing: "border-box",
                  transition: "all 0.2s ease",
                  fontFamily: "inherit",
                  background: "#ffffff"
                }}
                onFocus={(e) => {
                  e.currentTarget.style.borderColor = "#3b82f6";
                  e.currentTarget.style.outline = "none";
                  e.currentTarget.style.boxShadow = "0 0 0 3px rgba(59, 130, 246, 0.1)";
                }}
                onBlur={(e) => {
                  e.currentTarget.style.borderColor = "#e5e7eb";
                  e.currentTarget.style.boxShadow = "none";
                }}
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              style={{
                width: "100%",
                padding: "14px",
                background: loading ? "#9ca3af" : "#3b82f6",
                color: "white",
                border: "none",
                borderRadius: "12px",
                fontSize: "16px",
                fontWeight: 600,
                cursor: loading ? "not-allowed" : "pointer",
                marginBottom: "20px",
                boxShadow: loading ? "none" : "0 1px 2px 0 rgba(0, 0, 0, 0.05)",
                transition: "all 0.2s ease"
              }}
              onMouseEnter={(e) => {
                if (!loading) {
                  e.currentTarget.style.background = "#2563eb";
                }
              }}
              onMouseLeave={(e) => {
                if (!loading) {
                  e.currentTarget.style.background = "#3b82f6";
                }
              }}
            >
              {loading ? (
                <span style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: "8px" }}>
                  <span style={{
                    width: "16px",
                    height: "16px",
                    border: "2px solid rgba(255,255,255,0.3)",
                    borderTop: "2px solid white",
                    borderRadius: "50%",
                    animation: "spin 0.8s linear infinite"
                  }} />
                  Creating account...
                </span>
              ) : (
                "Sign up"
              )}
            </button>
            
            <p style={{
              textAlign: "center",
              color: "#6b7280",
              fontSize: "14px"
            }}>
              Already have an account?{" "}
              <button
                type="button"
                onClick={() => {
                  const event = new CustomEvent("navigate", { detail: "Login" });
                  window.dispatchEvent(event);
                }}
                style={{
                  background: "none",
                  border: "none",
                  color: "#3b82f6",
                  cursor: "pointer",
                  textDecoration: "underline",
                  padding: 0,
                  fontWeight: 600,
                  fontSize: "14px"
                }}
              >
                Log in
              </button>
            </p>
          </form>
        </div>
      </div>

      <style>{`
        @keyframes float {
          0%, 100% {
            transform: translate(0, 0) scale(1);
          }
          50% {
            transform: translate(30px, -30px) scale(1.1);
          }
        }
      `}</style>
    </div>
  );
}