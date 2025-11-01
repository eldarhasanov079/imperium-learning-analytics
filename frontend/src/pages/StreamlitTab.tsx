export default function StreamlitTab() {
  return (
    <div style={{ 
      height: "calc(100vh - 140px)",
      border: "1px solid #e5e7eb",
      borderRadius: 8,
      overflow: "hidden",
      boxShadow: "0 1px 3px rgba(0,0,0,0.1)"
    }}>
      <iframe
        title="Streamlit Analytics"
        src="http://localhost:8501"
        style={{ 
          width: "100%", 
          height: "100%", 
          border: "none",
          display: "block"
        }}
        allow="fullscreen"
      />
    </div>
  );
}
