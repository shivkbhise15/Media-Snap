const API_BASE = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");

async function parseJsonResponse(res) {
  let data = null;
  try {
    data = await res.json();
  } catch {
    // Non-JSON response
  }
  if (!res.ok) {
    const message = data?.detail || data?.message || `Request failed (${res.status})`;
    throw new Error(message);
  }
  return data;
}

export async function fetchMediaInfo(platform, url) {
  const res = await fetch(`${API_BASE}/api/${platform}/info`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });
  return parseJsonResponse(res);
}

export async function startDownloadJob(platform, url, quality) {
  const res = await fetch(`${API_BASE}/api/${platform}/download`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url, quality }),
  });
  return parseJsonResponse(res);
}

export async function fetchJobStatus(platform, jobId) {
  const res = await fetch(`${API_BASE}/api/${platform}/status/${encodeURIComponent(jobId)}`);
  return parseJsonResponse(res);
}

export function getDownloadFileUrl(platform, jobId) {
  return `${API_BASE}/api/${platform}/file/${encodeURIComponent(jobId)}`;
}
