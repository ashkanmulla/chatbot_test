export function isAuthenticated(): boolean {
  return sessionStorage.getItem("isAuthenticated") === "true";
}

export function getUsername(): string | null {
  return sessionStorage.getItem("username");
}

export function logout(): void {
  sessionStorage.removeItem("isAuthenticated");
  sessionStorage.removeItem("username");
}
