const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api";

export async function getHealth() {
  const res = await fetch(`${API}/health`);
  return res.json();
}

export async function getWeekly(module_id?: string, week?: number) {
  const q = new URLSearchParams();
  if (module_id) q.set("module_id", module_id);
  if (week) q.set("week", String(week));
  const res = await fetch(`${API}/engagement/weekly?${q.toString()}`);
  return res.json();
}

// Auth API calls
export async function syncUser(
  firebase_uid: string,
  email: string,
  full_name?: string,
  photo_url?: string,
  email_verified?: boolean
) {
  const res = await fetch(`${API}/auth/sync`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      firebase_uid,
      email,
      full_name,
      photo_url,
      email_verified,
    }),
  });
  if (!res.ok) {
    const errorText = await res.text();
    console.error("Sync user error:", errorText);
    throw new Error(`Failed to sync user: ${res.statusText}`);
  }
  return res.json();
}

export async function getCurrentUser(firebase_uid: string) {
  const res = await fetch(`${API}/auth/me?firebase_uid=${firebase_uid}`);
  if (!res.ok) {
    throw new Error(`Failed to get user: ${res.statusText}`);
  }
  return res.json();
}

export async function updateUser(firebase_uid: string, updates: {
  full_name?: string;
  preferences?: Record<string, any>;
}) {
  const res = await fetch(`${API}/auth/me?firebase_uid=${firebase_uid}`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(updates),
  });
  if (!res.ok) {
    throw new Error(`Failed to update user: ${res.statusText}`);
  }
  return res.json();
}

// Health check endpoints
export async function checkDatabase() {
  const res = await fetch(`${API}/health/db`);
  return res.json();
}

export async function checkAuth() {
  const res = await fetch(`${API}/health/auth`);
  return res.json();
}

export async function checkEngagement() {
  const res = await fetch(`${API}/engagement/weekly`);
  return res.json();
}
