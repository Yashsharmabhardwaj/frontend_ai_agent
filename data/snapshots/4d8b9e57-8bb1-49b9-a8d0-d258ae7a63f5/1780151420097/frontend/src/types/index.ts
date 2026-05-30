export interface Car {
  id: string;
  name: string;
  team: string;
  model_year: number;
  engine: string;
  horsepower: number;
  top_speed_kmh: number;
  weight_kg: number;
  aerodynamics_score: number;
  downforce_kg: number;
  zero_to_100_ms: number;
  primary_color: string;
  secondary_color: string;
  model_url: string | null;
  thumbnail_url: string | null;
  gallery_urls: string[] | null;
  specs: Record<string, any> | null;
  is_active: boolean;
}

export interface CarStats {
  top_speed: number;
  horsepower: number;
  acceleration_0_100: number;
  downforce: number;
  aerodynamics: number;
  weight_power_ratio: number;
}

export interface Driver {
  id: string;
  name: string;
  number: number;
  team: string;
  nationality: string;
  birth_date: string | null;
  portrait_url: string | null;
  helmet_url: string | null;
  bio: string | null;
  championships: number;
  race_wins: number;
  podiums: number;
  pole_positions: number;
  fastest_laps: number;
  is_active: boolean;
}

export interface DriverStats {
  championships: number;
  race_wins: number;
  podiums: number;
  pole_positions: number;
  fastest_laps: number;
  races_entered?: number;
  points_scored?: number;
  seasons_active?: number;
}

export interface Race {
  id: string;
  name: string;
  circuit_name: string;
  country: string;
  round_number: number;
  season_year: number;
  date: string;
  track_length_km: number;
  laps: number;
  lap_record_time: string | null;
  lap_record_holder_id: string | null;
  lap_record_holder_name: string | null;
  weather_conditions: string | null;
  track_map_url: string | null;
  status: 'upcoming' | 'live' | 'completed' | 'cancelled';
  broadcast_url: string | null;
  highlights_urls: string[] | null;
}

export interface RaceSchedule {
  current_round: number;
  total_rounds: number;
  next_race: Race | null;
  upcoming_races: Race[];
}

export interface User {
  id: string;
  email: string;
  name: string;
  team: string | null;
  role: 'fan' | 'admin';
  avatar_url: string | null;
}

export interface TelemetryDashboard {
  driver_id: string;
  driver_name: string;
  current_lap: number;
  best_lap_time: string;
  last_lap_time: string;
  sector_times: number[];
  speed_history: number[];
  drs_activations: number;
  tire_wear?: number;
  fuel_remaining?: number;
}

// API Types
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  limit: number;
  pages: number;
}

export interface APIResponse<T> {
  success: boolean;
  data: T | null;
  message: string | null;
}

// Component Props
export interface SectionProps {
  className?: string;
  children: React.ReactNode;
}

export interface AnimatedCounterProps {
  value: number;
  duration?: number;
  suffix?: string;
  prefix?: string;
  decimals?: number;
}

export interface CarCardProps {
  car: Car;
  index: number;
}

export interface DriverCardProps {
  driver: Driver;
  index: number;
}

// Store Types
export interface AppState {
  currentSection: string;
  isLoading: boolean;
  soundEnabled: boolean;
  setCurrentSection: (section: string) => void;
  setLoading: (loading: boolean) => void;
  toggleSound: () => void;
}
