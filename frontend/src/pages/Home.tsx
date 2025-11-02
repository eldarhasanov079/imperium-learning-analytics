import { useState, useEffect } from "react";
import { useAuth } from "../contexts/AuthContext";

export default function Home() {
  const { currentUser, dbUser } = useAuth();

  const navigateTo = (tab: string) => {
    const event = new CustomEvent("navigate", { detail: tab });
    window.dispatchEvent(event);
  };

  return (
    <div>
      {/* Hero Section */}
      <div style={{
        background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)",
        borderRadius: "20px",
        padding: "48px 40px",
        marginBottom: "40px",
        color: "white",
        boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)",
      }}>
        <h1 style={{ 
          fontSize: "2.5rem", 
          marginBottom: "12px", 
          fontWeight: 700,
          lineHeight: 1.2,
        }}>
          Welcome back{currentUser ? `, ${currentUser.email?.split("@")[0]}` : ""}
        </h1>
        <p style={{ 
          fontSize: "1.125rem",
          opacity: 0.95,
        }}>
          Ready to take control of your learning?
        </p>
      </div>

      {/* Student ID Badge */}
      {dbUser?.student_id && (
        <div style={{
          marginBottom: "40px",
          display: "inline-flex",
          alignItems: "center",
          gap: "12px",
          padding: "12px 20px",
          background: "#f9fafb",
          border: "1px solid #e5e7eb",
          borderRadius: "12px",
          fontSize: "0.875rem"
        }}>
          <span style={{ color: "#6b7280", fontWeight: 500 }}>Student ID:</span>
          <span style={{ 
            color: "#111827", 
            fontWeight: 600,
            fontFamily: "monospace"
          }}>
            {dbUser.student_id}
          </span>
        </div>
      )}

      {/* Quick Access Cards */}
      <div style={{ 
        display: "grid", 
        gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))", 
        gap: 24,
      }}>
        <div style={{ 
          padding: "32px", 
          background: "#ffffff",
          borderRadius: "16px",
          border: "1px solid #e5e7eb",
          boxShadow: "0 1px 3px 0 rgba(0, 0, 0, 0.1)",
          transition: "all 0.2s ease",
          cursor: "pointer",
        }}
        onMouseEnter={(e) => {
          e.currentTarget.style.transform = "translateY(-4px)";
          e.currentTarget.style.boxShadow = "0 4px 6px -1px rgba(0, 0, 0, 0.1)";
          e.currentTarget.style.borderColor = "#3b82f6";
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.transform = "translateY(0)";
          e.currentTarget.style.boxShadow = "0 1px 3px 0 rgba(0, 0, 0, 0.1)";
          e.currentTarget.style.borderColor = "#e5e7eb";
        }}
        onClick={() => navigateTo("Dashboard")}
        >
          <div style={{
            width: 48,
            height: 48,
            borderRadius: "12px",
            background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: "1.5rem",
            marginBottom: 16,
          }}>
            📊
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
            lineHeight: 1.6,
            marginBottom: 16
          }}>
            Dive deep into your engagement metrics, track progress across modules, and see how you compare with your cohort.
          </p>
          <div style={{
            display: "inline-flex",
            alignItems: "center",
            gap: "8px",
            color: "#3b82f6",
            fontWeight: 600,
            fontSize: "0.875rem"
          }}>
            Explore analytics →
          </div>
        </div>
        
        <div style={{ 
          padding: "32px", 
          background: "#ffffff",
          borderRadius: "16px",
          border: "1px solid #e5e7eb",
          boxShadow: "0 1px 3px 0 rgba(0, 0, 0, 0.1)",
          transition: "all 0.2s ease",
          cursor: "pointer",
        }}
        onMouseEnter={(e) => {
          e.currentTarget.style.transform = "translateY(-4px)";
          e.currentTarget.style.boxShadow = "0 4px 6px -1px rgba(0, 0, 0, 0.1)";
          e.currentTarget.style.borderColor = "#3b82f6";
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.transform = "translateY(0)";
          e.currentTarget.style.boxShadow = "0 1px 3px 0 rgba(0, 0, 0, 0.1)";
          e.currentTarget.style.borderColor = "#e5e7eb";
        }}
        onClick={() => navigateTo("Streamlit")}
        >
          <div style={{
            width: 48,
            height: 48,
            borderRadius: "12px",
            background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: "1.5rem",
            marginBottom: 16,
          }}>
            🧠
          </div>
          <h3 style={{ 
            marginBottom: "12px", 
            color: "#111827",
            fontSize: "1.25rem",
            fontWeight: 600
          }}>
            AI Insights
          </h3>
          <p style={{ 
            color: "#6b7280", 
            fontSize: "0.9375rem",
            lineHeight: 1.6,
            marginBottom: 16
          }}>
            Get personalized AI-powered nudges, recommendations, and insights tailored to your learning journey.
          </p>
          <div style={{
            display: "inline-flex",
            alignItems: "center",
            gap: "8px",
            color: "#3b82f6",
            fontWeight: 600,
            fontSize: "0.875rem"
          }}>
            View insights →
          </div>
        </div>
        
        <div style={{ 
          padding: "32px", 
          background: "#ffffff",
          borderRadius: "16px",
          border: "1px solid #e5e7eb",
          boxShadow: "0 1px 3px 0 rgba(0, 0, 0, 0.1)",
          transition: "all 0.2s ease",
          cursor: "pointer",
        }}
        onMouseEnter={(e) => {
          e.currentTarget.style.transform = "translateY(-4px)";
          e.currentTarget.style.boxShadow = "0 4px 6px -1px rgba(0, 0, 0, 0.1)";
          e.currentTarget.style.borderColor = "#3b82f6";
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.transform = "translateY(0)";
          e.currentTarget.style.boxShadow = "0 1px 3px 0 rgba(0, 0, 0, 0.1)";
          e.currentTarget.style.borderColor = "#e5e7eb";
        }}
        onClick={() => navigateTo("Account")}
        >
          <div style={{
            width: 48,
            height: 48,
            borderRadius: "12px",
            background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: "1.5rem",
            marginBottom: 16,
          }}>
            👤
          </div>
          <h3 style={{ 
            marginBottom: "12px", 
            color: "#111827",
            fontSize: "1.25rem",
            fontWeight: 600
          }}>
            Your Profile
          </h3>
          <p style={{ 
            color: "#6b7280", 
            fontSize: "0.9375rem",
            lineHeight: 1.6,
            marginBottom: 16
          }}>
            Manage your account settings, preferences, and view your personal dashboard overview.
          </p>
          <div style={{
            display: "inline-flex",
            alignItems: "center",
            gap: "8px",
            color: "#3b82f6",
            fontWeight: 600,
            fontSize: "0.875rem"
          }}>
            Go to profile →
          </div>
        </div>
      </div>

      {/* Info Section */}
      <div style={{
        marginTop: 48,
        padding: "40px",
        background: "#f9fafb",
        borderRadius: "16px",
        border: "1px solid #e5e7eb"
      }}>
        <h2 style={{
          fontSize: "1.5rem",
          fontWeight: 600,
          color: "#111827",
          marginBottom: 24,
          textAlign: "center"
        }}>
          How Imperium Helps You
        </h2>
        <div style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(250px, 1fr))",
          gap: 32,
        }}>
          <div style={{ textAlign: "center" }}>
            <div style={{ fontSize: "2.5rem", marginBottom: 12 }}>🎯</div>
            <h3 style={{ fontSize: "1.125rem", fontWeight: 600, color: "#111827", marginBottom: 8 }}>
              Track Progress
            </h3>
            <p style={{ fontSize: "0.875rem", color: "#6b7280", lineHeight: 1.6 }}>
              Real-time monitoring of lecture attendance, engagement, and activity across all your modules
            </p>
          </div>
          <div style={{ textAlign: "center" }}>
            <div style={{ fontSize: "2.5rem", marginBottom: 12 }}>🤖</div>
            <h3 style={{ fontSize: "1.125rem", fontWeight: 600, color: "#111827", marginBottom: 8 }}>
              AI Nudges
            </h3>
            <p style={{ fontSize: "0.875rem", color: "#6b7280", lineHeight: 1.6 }}>
              Receive personalized, empathetic reminders that help you stay consistent and catch up when needed
            </p>
          </div>
          <div style={{ textAlign: "center" }}>
            <div style={{ fontSize: "2.5rem", marginBottom: 12 }}>📈</div>
            <h3 style={{ fontSize: "1.125rem", fontWeight: 600, color: "#111827", marginBottom: 8 }}>
              Cohort Insights
            </h3>
            <p style={{ fontSize: "0.875rem", color: "#6b7280", lineHeight: 1.6 }}>
              Compare your engagement anonymously to understand where you stand in your cohort
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}