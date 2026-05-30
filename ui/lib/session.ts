const SESSION_KEY = "frontend-agent-session";

export interface SessionState {
  sessionId: string | null;
  framework: string;
  complexity: number;
  features: string[];
}

/**
 * Get the current session state from localStorage.
 */
export function getSession(): SessionState {
  if (typeof window === "undefined") {
    return defaultSession();
  }

  try {
    const stored = localStorage.getItem(SESSION_KEY);
    if (stored) {
      return JSON.parse(stored);
    }
  } catch {
    // Ignore parse errors
  }

  return defaultSession();
}

/**
 * Save session state to localStorage.
 */
export function saveSession(state: SessionState): void {
  if (typeof window === "undefined") return;
  localStorage.setItem(SESSION_KEY, JSON.stringify(state));
}

/**
 * Clear the current session (start fresh).
 */
export function clearSession(): void {
  if (typeof window === "undefined") return;
  localStorage.removeItem(SESSION_KEY);
}

/**
 * Update just the session ID after generation.
 */
export function updateSessionId(sessionId: string): void {
  const current = getSession();
  current.sessionId = sessionId;
  saveSession(current);
}

function defaultSession(): SessionState {
  return {
    sessionId: null,
    framework: "react",
    complexity: 3,
    features: [],
  };
}
