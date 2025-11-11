// API utility with session management

export async function apiRequest(url: string, options: RequestInit = {}) {
  const sessionId = sessionStorage.getItem("sessionId");
  
  const headers = {
    ...options.headers,
    "X-Session-Id": sessionId || "",
  };

  return fetch(url, {
    ...options,
    headers,
  });
}
