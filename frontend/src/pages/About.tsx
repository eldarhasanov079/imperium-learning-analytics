export default function About() {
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
          marginBottom: "12px",
          fontWeight: 700,
          lineHeight: 1.2
        }}>
          About Imperium
        </h1>
        <p style={{ 
          fontSize: "1.125rem",
          opacity: 0.95
        }}>
          First aid for consistency
        </p>
      </div>
      
      {/* Feature Tiles */}
      <div style={{ 
        display: "grid", 
        gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))", 
        gap: 24,
        marginBottom: 40
      }}>
        <div style={{
          padding: "32px",
          background: "#ffffff",
          borderRadius: "16px",
          border: "1px solid #e5e7eb",
          boxShadow: "0 1px 3px 0 rgba(0, 0, 0, 0.1)"
        }}>
          <div style={{
            fontSize: "40px",
            marginBottom: "16px"
          }}>
            🎯
          </div>
          <h3 style={{
            fontSize: "1.25rem",
            fontWeight: 600,
            color: "#111827",
            marginBottom: "12px"
          }}>
            The Problem
          </h3>
          <p style={{
            fontSize: "0.9375rem",
            color: "#6b7280",
            lineHeight: 1.6
          }}>
            Students at Imperial College face intense pressure, fast-paced lectures, and demanding coursework. It's easy to lose track of whether you're really keeping up.
          </p>
        </div>

        <div style={{
          padding: "32px",
          background: "#ffffff",
          borderRadius: "16px",
          border: "1px solid #e5e7eb",
          boxShadow: "0 1px 3px 0 rgba(0, 0, 0, 0.1)"
        }}>
          <div style={{
            fontSize: "40px",
            marginBottom: "16px"
          }}>
            💡
          </div>
          <h3 style={{
            fontSize: "1.25rem",
            fontWeight: 600,
            color: "#111827",
            marginBottom: "12px"
          }}>
            Our Solution
          </h3>
          <p style={{
            fontSize: "0.9375rem",
            color: "#6b7280",
            lineHeight: 1.6
          }}>
            Imperium transforms raw activity data into simple, meaningful insights. We answer one question every week: "How am I really doing?"
          </p>
        </div>

        <div style={{
          padding: "32px",
          background: "#ffffff",
          borderRadius: "16px",
          border: "1px solid #e5e7eb",
          boxShadow: "0 1px 3px 0 rgba(0, 0, 0, 0.1)"
        }}>
          <div style={{
            fontSize: "40px",
            marginBottom: "16px"
          }}>
            🤖
          </div>
          <h3 style={{
            fontSize: "1.25rem",
            fontWeight: 600,
            color: "#111827",
            marginBottom: "12px"
          }}>
            AI Nudges
          </h3>
          <p style={{
            fontSize: "0.9375rem",
            color: "#6b7280",
            lineHeight: 1.6
          }}>
            Get personalized, empathetic reminders that help you stay consistent and catch up when needed. Each nudge is clear and transparent.
          </p>
        </div>
      </div>

      {/* How It Works */}
      <div style={{
        padding: "40px",
        background: "#f9fafb",
        borderRadius: "20px",
        border: "1px solid #e5e7eb",
        marginBottom: 40
      }}>
        <h2 style={{
          fontSize: "1.5rem",
          fontWeight: 600,
          color: "#111827",
          marginBottom: 24,
          textAlign: "center"
        }}>
          How It Works
        </h2>
        <div style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
          gap: 32
        }}>
          <div style={{ textAlign: "center" }}>
            <div style={{ fontSize: "2.5rem", marginBottom: 12 }}>📊</div>
            <h3 style={{ fontSize: "1rem", fontWeight: 600, color: "#111827", marginBottom: 8 }}>
              Track Activity
            </h3>
            <p style={{ fontSize: "0.875rem", color: "#6b7280", lineHeight: 1.6 }}>
              Lecture attendance, Panopto views, EdStem interactions
            </p>
          </div>
          <div style={{ textAlign: "center" }}>
            <div style={{ fontSize: "2.5rem", marginBottom: 12 }}>📈</div>
            <h3 style={{ fontSize: "1rem", fontWeight: 600, color: "#111827", marginBottom: 8 }}>
              Compare & Analyze
            </h3>
            <p style={{ fontSize: "0.875rem", color: "#6b7280", lineHeight: 1.6 }}>
              See how your engagement compares to your cohort
            </p>
          </div>
          <div style={{ textAlign: "center" }}>
            <div style={{ fontSize: "2.5rem", marginBottom: 12 }}>💬</div>
            <h3 style={{ fontSize: "1rem", fontWeight: 600, color: "#111827", marginBottom: 8 }}>
              Get Nudged
            </h3>
            <p style={{ fontSize: "0.875rem", color: "#6b7280", lineHeight: 1.6 }}>
              Receive gentle suggestions to stay on track
            </p>
          </div>
        </div>
      </div>

      {/* Tech Stack */}
      <div style={{
        padding: "32px",
        background: "#ffffff",
        borderRadius: "16px",
        border: "1px solid #e5e7eb",
        boxShadow: "0 1px 3px 0 rgba(0, 0, 0, 0.1)"
      }}>
        <h2 style={{
          fontSize: "1.5rem",
          fontWeight: 600,
          color: "#111827",
          marginBottom: 20,
          textAlign: "center"
        }}>
          Built for Clarity
        </h2>
        <div style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(250px, 1fr))",
          gap: 24
        }}>
          <div>
            <h3 style={{
              fontSize: "1rem",
              fontWeight: 600,
              color: "#111827",
              marginBottom: 8
            }}>
              Backend
            </h3>
            <p style={{
              fontSize: "0.875rem",
              color: "#6b7280"
            }}>
              Python FastAPI, Neon PostgreSQL
            </p>
          </div>
          <div>
            <h3 style={{
              fontSize: "1rem",
              fontWeight: 600,
              color: "#111827",
              marginBottom: 8
            }}>
              Frontend
            </h3>
            <p style={{
              fontSize: "0.875rem",
              color: "#6b7280"
            }}>
              React, Streamlit, TypeScript, Firebase
            </p>
          </div>
          <div>
            <h3 style={{
              fontSize: "1rem",
              fontWeight: 600,
              color: "#111827",
              marginBottom: 8
            }}>
              AI Engine
            </h3>
            <p style={{
              fontSize: "0.875rem",
              color: "#6b7280"
            }}>
              Ollama-powered Nudge Engine
            </p>
          </div>
        </div>
        <p style={{
          fontSize: "0.875rem",
          color: "#6b7280",
          marginTop: 24,
          textAlign: "center",
          fontStyle: "italic"
        }}>
          Built by DeepLearners — a team of Imperial students
        </p>
      </div>
    </div>
  );
}