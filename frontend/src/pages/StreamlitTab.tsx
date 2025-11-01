import { useEffect, useRef } from "react";

export default function StreamlitTab() {
  const iframeRef = useRef<HTMLIFrameElement>(null);

  useEffect(() => {
    // Inject CSS to make Streamlit blend seamlessly
    if (iframeRef.current?.contentWindow) {
      try {
        const iframe = iframeRef.current.contentWindow;
        // This will be handled via Streamlit config
      } catch (e) {
        // Cross-origin restrictions
      }
    }
  }, []);

  return (
    <div style={{ 
      width: "100%",
      height: "calc(100vh - 100px)",
      position: "relative",
      overflow: "hidden",
      background: "#ffffff"
    }}>
      <iframe
        ref={iframeRef}
        title="Streamlit Analytics"
        src="http://localhost:8501"
        style={{ 
          width: "100%", 
          height: "100%", 
          border: "none",
          display: "block",
          margin: 0,
          padding: 0
        }}
        allow="fullscreen"
        loading="lazy"
      />
    </div>
  );
}
