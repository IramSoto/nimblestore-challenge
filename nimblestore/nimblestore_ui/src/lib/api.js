const API_BASE = "http://0.0.0.0:8000";

export async function apiGet(path) {
	const res = await fetch(`${API_BASE}${path}`);
	if (!res.ok) {
		let detail = "";
		try {
			const data = await res.json();
			detail = data?.detail || data?.error || JSON.stringify(data);
		} catch {
			detail = await res.text();
		}
		throw new Error(`HTTP ${res.status}: ${detail || res.statusText}`);
	}
	return res.json();
}

export async function apiPatch(path, body) {
  const res = await fetch(`${API_BASE}${path}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  if (!res.ok) {
    let detail = "";
    try {
      const data = await res.json();
      detail = data?.detail || data?.error || JSON.stringify(data);
    } catch {
      detail = await res.text();
    }
    throw new Error(`HTTP ${res.status}: ${detail || res.statusText}`);
  }

  return res.json();
}

export async function apiPost(path, body) {
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(body),
  });

  if (!res.ok) {
    let detail = "";
    try {
      const data = await res.json();
      detail = data?.detail || data?.error || JSON.stringify(data);
    } catch {
      detail = await res.text();
    }

    throw new Error(`HTTP ${res.status}: ${detail || res.statusText}`);
  }

  return res.json();
}