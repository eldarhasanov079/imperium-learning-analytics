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
