export default function Home() {
  return (
    <div>
      <div style={{
        background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)",
        borderRadius: 16,
        padding: "48px 40px",
        marginBottom: 40,
        color: "white",
        boxShadow: "0 10px 15px -3px rgba(59, 130, 246, 0.3)"
      }}>
        <h1 style={{ 
          fontSize: "3rem", 
          marginBottom: "16px", 
          fontWeight: 700,
          lineHeight: 1.2
        }}>
          Welcome to StudyCoach
        </h1>
        <p style={{ 
          fontSize: "1.25rem", 
          marginBottom: "8px",
          opacity: 0.95
        }}>
          Your learning analytics and coaching platform
        </p>
        <p style={{ 
          fontSize: "1rem",
          opacity: 0.85,
          fontStyle: "italic",
          marginTop: 8
        }}>
          First aid for consistency
        </p>
      </div>

      <div style={{ 
        display: "grid", 
        gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))", 
        gap: 24,
        marginTop: 8
      }}>
        <div style={{ 
          padding: "32px", 
          background: "rgba(255, 255, 255, 0.9)",
          backdropFilter: "blur(10px)",
          borderRadius: 16,
          border: "1px solid rgba(59, 130, 246, 0.1)",
          boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)",
          transition: "all 0.3s ease",
          cursor: "pointer"
        }}
        onMouseEnter={(e) => {
          e.currentTarget.style.transform = "translateY(-4px)";
          e.currentTarget.style.boxShadow = "0 10px 15px -3px rgba(0, 0, 0, 0.15)";
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.transform = "translateY(0)";
          e.currentTarget.style.boxShadow = "0 4px 6px -1px rgba(0, 0, 0, 0.1)";
        }}
        >
          <div style={{
            width: 48,
            height: 48,
            borderRadius: 12,
            background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: "1.5rem",
            marginBottom: 16,
            boxShadow: "0 4px 6px -1px rgba(59, 130, 246, 0.3)"
          }}>
            📊
          </div>
          <h3 style={{ 
            marginBottom: "12px", 
            color: "#111827",
            fontSize: "1.25rem",
            fontWeight: 600
          }}>
            Dashboard
          </h3>
          <p style={{ 
            color: "#6b7280", 
            fontSize: "0.9375rem",
            lineHeight: 1.6
          }}>
            View your engagement metrics and analytics in real-time
          </p>
        </div>
        
        <div style={{ 
          padding: "32px", 
          background: "rgba(255, 255, 255, 0.9)",
          backdropFilter: "blur(10px)",
          borderRadius: 16,
          border: "1px solid rgba(59, 130, 246, 0.1)",
          boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)",
          transition: "all 0.3s ease",
          cursor: "pointer"
        }}
        onMouseEnter={(e) => {
          e.currentTarget.style.transform = "translateY(-4px)";
          e.currentTarget.style.boxShadow = "0 10px 15px -3px rgba(0, 0, 0, 0.15)";
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.transform = "translateY(0)";
          e.currentTarget.style.boxShadow = "0 4px 6px -1px rgba(0, 0, 0, 0.1)";
        }}
        >
          <div style={{
            width: 48,
            height: 48,
            borderRadius: 12,
            background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: "1.5rem",
            marginBottom: 16,
            boxShadow: "0 4px 6px -1px rgba(59, 130, 246, 0.3)"
          }}>
            📈
          </div>
          <h3 style={{ 
            marginBottom: "12px", 
            color: "#111827",
            fontSize: "1.25rem",
            fontWeight: 600
          }}>
            Analytics
          </h3>
          <p style={{ 
            color: "#6b7280", 
            fontSize: "0.9375rem",
            lineHeight: 1.6
          }}>
            Explore detailed analytics with interactive dashboards
          </p>
        </div>
        
        <div style={{ 
          padding: "32px", 
          background: "rgba(255, 255, 255, 0.9)",
          backdropFilter: "blur(10px)",
          borderRadius: 16,
          border: "1px solid rgba(59, 130, 246, 0.1)",
          boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)",
          transition: "all 0.3s ease",
          cursor: "pointer"
        }}
        onMouseEnter={(e) => {
          e.currentTarget.style.transform = "translateY(-4px)";
          e.currentTarget.style.boxShadow = "0 10px 15px -3px rgba(0, 0, 0, 0.15)";
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.transform = "translateY(0)";
          e.currentTarget.style.boxShadow = "0 4px 6px -1px rgba(0, 0, 0, 0.1)";
        }}
        >
          <div style={{
            width: 48,
            height: 48,
            borderRadius: 12,
            background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: "1.5rem",
            marginBottom: 16,
            boxShadow: "0 4px 6px -1px rgba(59, 130, 246, 0.3)"
          }}>
            💡
          </div>
          <h3 style={{ 
            marginBottom: "12px", 
            color: "#111827",
            fontSize: "1.25rem",
            fontWeight: 600
          }}>
            Insights
          </h3>
          <p style={{ 
            color: "#6b7280", 
            fontSize: "0.9375rem",
            lineHeight: 1.6
          }}>
            Get personalized nudges and AI-powered recommendations
          </p>
        </div>
      </div>
    </div>
  );
}
