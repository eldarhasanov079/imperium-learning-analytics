export default function About() {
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
          About StudyCoach
        </h1>
        <p style={{ 
          fontSize: "1.125rem",
          opacity: 0.95,
          fontStyle: "italic"
        }}>
          First aid for consistency
        </p>
      </div>
      
      <div style={{ maxWidth: "800px" }}>
        <div style={{
          padding: "32px",
          background: "rgba(255, 255, 255, 0.9)",
          backdropFilter: "blur(10px)",
          borderRadius: 16,
          border: "1px solid rgba(59, 130, 246, 0.1)",
          marginBottom: 24,
          boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)"
        }}>
          <p style={{ 
            fontSize: "1.125rem", 
            color: "#374151", 
            marginBottom: 20, 
            lineHeight: 1.8
          }}>
            StudyCoach is a learning analytics platform designed to help students and educators
            track engagement, identify learning patterns, and receive personalized coaching insights.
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
            fontSize: "1.75rem", 
            marginBottom: 20, 
            color: "#111827",
            fontWeight: 600
          }}>
            Features
          </h2>
          <ul style={{ 
            color: "#374151", 
            lineHeight: 2, 
            paddingLeft: 24,
            fontSize: "1rem"
          }}>
            <li style={{ marginBottom: 8 }}>📊 Real-time engagement tracking</li>
            <li style={{ marginBottom: 8 }}>📈 Interactive analytics dashboards</li>
            <li style={{ marginBottom: 8 }}>💡 AI-powered personalized nudges</li>
            <li style={{ marginBottom: 8 }}>📚 Attendance and participation metrics</li>
            <li style={{ marginBottom: 8 }}>🎯 Cohort comparisons and benchmarks</li>
          </ul>
        </div>

        <div style={{ 
          padding: "24px 32px", 
          background: "linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%)",
          borderRadius: 16,
          border: "1px solid rgba(59, 130, 246, 0.2)",
          boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)"
        }}>
          <p style={{ 
            color: "#1e40af", 
            margin: 0,
            fontSize: "1rem",
            fontWeight: 500
          }}>
            <strong>Tech Stack:</strong> FastAPI, React, Streamlit, TypeScript, Firebase
          </p>
        </div>
      </div>
    </div>
  );
}
