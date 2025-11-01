export default function Home() {
  return (
    <div>
      <h1 style={{ fontSize: "2rem", marginBottom: "16px", color: "#111827" }}>
        Welcome to StudyCoach
      </h1>
      <p style={{ fontSize: "1.125rem", color: "#6b7280", marginBottom: "24px" }}>
        Your learning analytics and coaching platform
      </p>
      <div style={{ 
        display: "grid", 
        gridTemplateColumns: "repeat(auto-fit, minmax(250px, 1fr))", 
        gap: "20px",
        marginTop: "32px"
      }}>
        <div style={{ 
          padding: "24px", 
          background: "#f9fafb", 
          borderRadius: 8,
          border: "1px solid #e5e7eb"
        }}>
          <h3 style={{ marginBottom: "8px", color: "#111827" }}>📊 Dashboard</h3>
          <p style={{ color: "#6b7280", fontSize: "0.875rem" }}>
            View your engagement metrics and analytics
          </p>
        </div>
        <div style={{ 
          padding: "24px", 
          background: "#f9fafb", 
          borderRadius: 8,
          border: "1px solid #e5e7eb"
        }}>
          <h3 style={{ marginBottom: "8px", color: "#111827" }}>📈 Analytics</h3>
          <p style={{ color: "#6b7280", fontSize: "0.875rem" }}>
            Explore detailed analytics with Streamlit
          </p>
        </div>
        <div style={{ 
          padding: "24px", 
          background: "#f9fafb", 
          borderRadius: 8,
          border: "1px solid #e5e7eb"
        }}>
          <h3 style={{ marginBottom: "8px", color: "#111827" }}>💡 Insights</h3>
          <p style={{ color: "#6b7280", fontSize: "0.875rem" }}>
            Get personalized nudges and recommendations
          </p>
        </div>
      </div>
    </div>
  );
}
