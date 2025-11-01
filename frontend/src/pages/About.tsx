export default function About() {
  return (
    <div>
      <h1 style={{ fontSize: "2rem", marginBottom: "16px", color: "#111827" }}>
        About StudyCoach
      </h1>
      <div style={{ maxWidth: "800px" }}>
        <p style={{ fontSize: "1.125rem", color: "#374151", marginBottom: "16px", lineHeight: "1.6" }}>
          StudyCoach is a learning analytics platform designed to help students and educators
          track engagement, identify learning patterns, and receive personalized coaching insights.
        </p>
        <div style={{ marginTop: "32px" }}>
          <h2 style={{ fontSize: "1.5rem", marginBottom: "12px", color: "#111827" }}>
            Features
          </h2>
          <ul style={{ color: "#374151", lineHeight: "1.8", paddingLeft: "24px" }}>
            <li>📊 Real-time engagement tracking</li>
            <li>📈 Interactive analytics dashboards</li>
            <li>💡 AI-powered personalized nudges</li>
            <li>📚 Attendance and participation metrics</li>
            <li>🎯 Cohort comparisons and benchmarks</li>
          </ul>
        </div>
        <div style={{ marginTop: "32px", padding: "20px", background: "#eff6ff", borderRadius: 8 }}>
          <p style={{ color: "#1e40af", margin: 0 }}>
            <strong>Tech Stack:</strong> FastAPI, React, Streamlit, TypeScript
          </p>
        </div>
      </div>
    </div>
  );
}
