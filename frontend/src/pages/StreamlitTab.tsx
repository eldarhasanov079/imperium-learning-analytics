import { useState, useEffect } from "react";
import { useAuth } from "../contexts/AuthContext";

export default function StreamlitTab() {
  const { currentUser, dbUser } = useAuth();
  const [streamlitError, setStreamlitError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [streamlitUrl, setStreamlitUrl] = useState("http://localhost:8501/");

  useEffect(() => {
    // Check if Streamlit is accessible
    const checkStreamlit = async () => {
      try {
        const response = await fetch("http://localhost:8501/_stcore/health", {
          method: "GET",
        });
        if (response.ok) {
          setStreamlitError(null);
        } else {
          setStreamlitError("Streamlit is running but not responding correctly.");
        }
      } catch (error) {
        // If fetch fails, it might be CORS or Streamlit isn't ready yet
        // Don't set error immediately - let the iframe try to load
        console.log("Streamlit health check failed, but iframe will try anyway");
      } finally {
        setIsLoading(false);
      }
    };

    // Check after a short delay to allow Streamlit to start
    const timeout = setTimeout(checkStreamlit, 1500);
    return () => clearTimeout(timeout);
  }, []);

  // Build Streamlit URL with Firebase UID if available
  useEffect(() => {
    if (currentUser) {
      // Ensure we use the FULL Firebase UID - don't truncate it!
      const fullFirebaseUid = currentUser.uid;
      console.log("Setting Streamlit URL with Firebase UID:", fullFirebaseUid);
      
      // Pass Firebase UID via URL params so Streamlit can automatically fetch modules
      const url = new URL("http://localhost:8501/");
      // Use encodeURIComponent to ensure the full UID is properly encoded
      url.searchParams.set("firebase_uid", fullFirebaseUid);
      setStreamlitUrl(url.toString());
      
      console.log("Streamlit URL set to:", url.toString());
    }
  }, [currentUser]);

  return (
    <div style={{ 
      width: "100%",
      height: "calc(100vh - 140px)",
      position: "relative",
      overflow: "hidden",
      background: "#ffffff"
    }}>
      {isLoading && (
        <div style={{
          position: "absolute",
          top: "50%",
          left: "50%",
          transform: "translate(-50%, -50%)",
          zIndex: 10,
          textAlign: "center",
          color: "#6b7280"
        }}>
          <div style={{
            width: 50,
            height: 50,
            border: "4px solid #e5e7eb",
            borderTop: "4px solid #3b82f6",
            borderRadius: "50%",
            animation: "spin 1s linear infinite",
            margin: "0 auto 20px"
          }} />
          <div style={{ fontSize: "1rem", fontWeight: 500, marginTop: 12 }}>
            Loading Streamlit dashboard...
          </div>
          <div style={{ fontSize: "0.875rem", color: "#9ca3af", marginTop: 8 }}>
            {currentUser ? `Loading modules for ${currentUser.email}` : "Initializing..."}
          </div>
        </div>
      )}
      
      {streamlitError && !isLoading && (
        <div style={{
          position: "absolute",
          top: "20px",
          left: "50%",
          transform: "translateX(-50%)",
          padding: "16px 24px",
          background: "#fef2f2",
          border: "1px solid #fecaca",
          borderRadius: 12,
          color: "#dc2626",
          zIndex: 10,
          textAlign: "center",
          maxWidth: "600px",
          boxShadow: "0 4px 6px rgba(0,0,0,0.1)"
        }}>
          <div style={{ fontSize: "1rem", fontWeight: 600, marginBottom: 4 }}>
            ⚠️ Streamlit Dashboard Not Available
          </div>
          <div style={{ fontSize: "0.875rem", marginTop: 8 }}>
            {streamlitError}
          </div>
          <div style={{ fontSize: "0.8125rem", marginTop: 12, color: "#6b7280" }}>
            To start Streamlit, run:
          </div>
          <code style={{ 
            display: "block",
            background: "#f3f4f6", 
            padding: "8px 12px", 
            borderRadius: 6,
            marginTop: 8,
            fontSize: "0.8125rem",
            color: "#111827"
          }}>
            ./run-streamlit.sh
          </code>
        </div>
      )}
      
      {!currentUser && (
        <div style={{
          position: "absolute",
          top: "50%",
          left: "50%",
          transform: "translate(-50%, -50%)",
          zIndex: 10,
          textAlign: "center",
          padding: "32px",
          background: "rgba(255, 255, 255, 0.95)",
          borderRadius: 16,
          boxShadow: "0 10px 15px rgba(0,0,0,0.1)",
          maxWidth: "500px"
        }}>
          <div style={{ fontSize: "1.25rem", fontWeight: 600, marginBottom: 12, color: "#111827" }}>
            🔐 Authentication Required
          </div>
          <div style={{ fontSize: "1rem", color: "#6b7280" }}>
            Please log in to view your module analytics
          </div>
        </div>
      )}
      
      <iframe
        title="Imperium Analytics Dashboard"
        src={streamlitUrl}
        style={{ 
          width: "100%", 
          height: "100%", 
          border: "none",
          display: "block",
          margin: 0,
          padding: 0,
          background: "#ffffff",
          visibility: isLoading ? "hidden" : "visible"
        }}
        allow="fullscreen"
        sandbox="allow-same-origin allow-scripts allow-forms allow-popups allow-popups-to-escape-sandbox"
        onLoad={() => {
          setIsLoading(false);
          setStreamlitError(null);
        }}
      />
    </div>
  );
}
