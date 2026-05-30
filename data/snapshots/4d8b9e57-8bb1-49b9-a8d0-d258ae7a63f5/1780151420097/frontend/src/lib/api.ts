import type { 
  Car, CarStats, Driver, DriverStats, Race, RaceSchedule, 
  TelemetryDashboard, User, PaginatedResponse, APIResponse 
} from '@/types'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

class ApiError extends Error {
  constructor(public status: number, public data: any) {
    super(data?.detail || `Request failed: ${status}`)
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = localStorage.getItem('access_token')
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string>),
  }
  if (token) headers['Authorization'] = `Bearer ${token}`

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers })

  if (!res.ok) {
    const data = await res.json().catch(() => ({}))
    throw new ApiError(res.status, data)
  }
  return res.json()
}

export const api = {
  // Cars
  getCars: (params?: { team?: string; year?: number; page?: number; limit?: number }) => {
    const query = new URLSearchParams(params as Record<string, string>).toString()
    return request<PaginatedResponse<Car>>(`/api/cars/${query ? `?${query}` : ''}`)
  },
  getFeaturedCars: () => request<APIResponse<Car[]>>(`/api/cars/featured?limit=3`),
  getCar: (id: string) => request<Car>(`/api/cars/${id}`),
  getCarStats: (id: string) => request<CarStats>(`/api/cars/${id}/stats`),
  
  // Drivers
  getDrivers: (params?: { team?: string; nationality?: string; active_only?: boolean }) => {
    const query = new URLSearchParams(params as Record<string, string>).toString()
    return request<PaginatedResponse<Driver>>(`/api/drivers/${query ? `?${query}` : ''}`)
  },
  getFeaturedDrivers: () => request<APIResponse<Driver[]>>(`/api/drivers/featured?limit=4`),
  getDriver: (id: string) => request<Driver>(`/api/drivers/${id}`),
  getDriverStats: (id: string) => request<DriverStats>(`/api/drivers/${id}/stats`),
  
  // Races
  getRaces: (params?: { season?: number; status?: string }) => {
    const query = new URLSearchParams(params as Record<string, string>).toString()
    return request<PaginatedResponse<Race>>(`/api/races/${query ? `?${query}` : ''}`)
  },
  getRaceSchedule: () => request<RaceSchedule>(`/api/races/schedule`),
  getLiveRace: () => request<APIResponse<Race | null>>(`/api/races/live`),
  getRace: (id: string) => request<Race>(`/api/races/${id}`),
  
  // Telemetry
  getTelemetry: (raceId: string, driverId: string) => 
    request<TelemetryDashboard>(`/api/telemetry/race/${raceId}/driver/${driverId}`),
  
  // Auth
  login: (email: string, password: string) => 
    request<{ user: User; tokens: { access_token: string } }>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }),
  register: (data: { email: string; password: string; name: string; team?: string }) => 
    request<{ user: User; tokens: { access_token: string } }>('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  getMe: () => request<User>('/api/auth/me'),
}

export { ApiError }
