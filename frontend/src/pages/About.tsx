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
          🧠 About Imperium
        </h1>
        <p style={{ 
          fontSize: "1.125rem",
          opacity: 0.95,
          fontStyle: "italic"
        }}>
          First aid for consistency
        </p>
      </div>
      
      <div style={{ maxWidth: "900px" }}>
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
            At Imperial College London, students are surrounded by world-class opportunities — but also by pressure. 
            Between fast-paced lectures, demanding coursework, and overflowing schedules, it's easy to lose track of 
            whether you're really keeping up. <strong>Imperium</strong> was created to change that.
          </p>
          
          <p style={{ 
            fontSize: "1.125rem", 
            color: "#374151", 
            marginBottom: 20, 
            lineHeight: 1.8
          }}>
            <strong>Imperium</strong> is a student-centred learning-analytics platform that helps you take command 
            of your own progress. It transforms raw activity traces — like lecture attendance, Panopto viewing data, 
            and interactions on EdStem or the LMS — into simple, meaningful insights. Instead of overwhelming graphs 
            or cryptic metrics, Imperium answers a single question every week:
          </p>
          
          <div style={{
            padding: "20px 24px",
            background: "linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%)",
            borderRadius: 12,
            border: "2px solid rgba(59, 130, 246, 0.2)",
            marginBottom: 24,
            textAlign: "center"
          }}>
            <p style={{ 
              fontSize: "1.5rem", 
              color: "#1e40af", 
              margin: 0,
              fontWeight: 600,
              fontStyle: "italic"
            }}>
              "How am I really doing?"
            </p>
          </div>

          <p style={{ 
            fontSize: "1.125rem", 
            color: "#374151", 
            marginBottom: 20, 
            lineHeight: 1.8
          }}>
            The system highlights how your engagement compares to your cohort, detects when activity dips below your 
            personal average, and gently suggests ways to catch up — from rewatching a lecture to revisiting a key 
            resource. Each nudge is clear, empathetic, and fully transparent, so you always understand why it was 
            triggered and how to act on it.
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
            🛠️ Built for Clarity
          </h2>
          
          <p style={{ 
            fontSize: "1rem", 
            color: "#374151", 
            marginBottom: 16, 
            lineHeight: 1.8
          }}>
            Behind the scenes, Imperium brings together a Python FastAPI backend, a React + Streamlit frontend, and a 
            Neon-hosted SQL database. An AI-powered <strong>Nudge Engine</strong> — built with Ollama — generates 
            personalised, human-sounding reminders tuned to different tones ("motivational", "calm", "direct").
          </p>

          <p style={{ 
            fontSize: "1rem", 
            color: "#374151", 
            marginBottom: 16, 
            lineHeight: 1.8
          }}>
            All analytics are rule-based and explainable, ensuring fairness and privacy while still offering a touch of 
            intelligence. What makes Imperium unique is its balance between data and empathy. We don't just measure 
            engagement — we support consistency, turning data into small wins and self-awareness.
          </p>

          <div style={{
            padding: "20px",
            background: "#f9fafb",
            borderRadius: 12,
            border: "1px solid #e5e7eb",
            marginTop: 20
          }}>
            <p style={{ 
              fontSize: "0.9375rem", 
              color: "#6b7280", 
              margin: 0, 
              lineHeight: 1.7,
              fontStyle: "italic"
            }}>
              Whether you're an undergraduate managing your first term or a postgraduate balancing research and 
              coursework, Imperium offers a moment of clarity each week — helping you learn smarter, not harder.
            </p>
          </div>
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
            👥 Built by DeepLearners
          </h2>
          
          <p style={{ 
            fontSize: "1rem", 
            color: "#374151", 
            marginBottom: 0, 
            lineHeight: 1.8
          }}>
            Built by <strong>DeepLearners</strong> — a team of Imperial students — Imperium is our contribution to 
            a calmer, more intentional learning experience.
          </p>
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
            <strong>Tech Stack:</strong> Python FastAPI, React, Streamlit, TypeScript, Firebase, Neon PostgreSQL, Ollama
          </p>
        </div>
      </div>
    </div>
  );
}
