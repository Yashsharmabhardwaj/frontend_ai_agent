## BACKEND INTEGRATION (a backend has been generated for this project)

A backend has been generated alongside this frontend. You MUST wire the frontend to consume its API.

### Required Frontend Files

In addition to your normal frontend output, include these:

```
src/lib/api.ts          # API client with fetch wrapper, auth token injection
src/lib/auth.ts         # Token storage (localStorage), login/logout helpers
src/hooks/useAuth.ts    # Auth state hook (current user, login, logout, register)
src/hooks/useApi.ts     # Generic API hook with loading/error states
src/types/api.ts        # TypeScript types matching backend schemas
```

### API Client Pattern

```typescript
// src/lib/api.ts
const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

class ApiError extends Error {
  constructor(public status: number, public data: any) {
    super(data?.detail || `Request failed: ${status}`);
  }
}

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = localStorage.getItem('access_token');
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string>),
  };
  if (token) headers['Authorization'] = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });

  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new ApiError(res.status, data);
  }
  return res.json();
}

export const api = {
  get:    <T>(path: string) => request<T>(path),
  post:   <T>(path: string, body: unknown) => request<T>(path, { method: 'POST', body: JSON.stringify(body) }),
  put:    <T>(path: string, body: unknown) => request<T>(path, { method: 'PUT', body: JSON.stringify(body) }),
  delete: <T>(path: string) => request<T>(path, { method: 'DELETE' }),
};
```

### Auth Hook Pattern

```typescript
// src/hooks/useAuth.ts
import { useState, useEffect, createContext, useContext } from 'react';
import { api } from '../lib/api';
import type { User, LoginRequest, RegisterRequest } from '../types/api';

interface AuthContextType {
  user: User | null;
  loading: boolean;
  login: (data: LoginRequest) => Promise<void>;
  register: (data: RegisterRequest) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    if (token) {
      api.get<User>('/api/users/me')
        .then(setUser)
        .catch(() => localStorage.removeItem('access_token'))
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  const login = async (data: LoginRequest) => {
    const res = await api.post<{ user: User; access_token: string }>('/api/auth/login', data);
    localStorage.setItem('access_token', res.access_token);
    setUser(res.user);
  };

  const register = async (data: RegisterRequest) => {
    const res = await api.post<{ user: User; access_token: string }>('/api/auth/register', data);
    localStorage.setItem('access_token', res.access_token);
    setUser(res.user);
  };

  const logout = () => {
    localStorage.removeItem('access_token');
    setUser(null);
  };

  return <AuthContext.Provider value={{ user, loading, login, register, logout }}>{children}</AuthContext.Provider>;
}

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
};
```

### Environment Variable

Include in your generated `.env.example`:
```
VITE_API_URL=http://localhost:8000
```

### TypeScript Types

The `src/types/api.ts` file MUST mirror the backend's Pydantic schemas exactly. Use the API Contract from the backend output as the source of truth.

### CORS Note

The backend already has CORS configured to accept the frontend origin. The frontend just needs to use the correct `VITE_API_URL`.

### Component Integration

Every component that displays data from the backend MUST:
1. Import the typed API client from `src/lib/api`
2. Use the typed response from `src/types/api.ts`
3. Handle loading and error states explicitly
4. Use the `useAuth` hook for protected pages

Do NOT mock or fake API responses. The backend is real. Call it.
