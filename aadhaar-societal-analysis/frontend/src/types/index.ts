// API Types for Aadhaar Societal Analysis

// Dashboard Types
export interface KPIResponse {
  total_enrollments: number;
  total_biometric_verifications: number;
  total_demographic_verifications: number;
  total_states: number;
  total_districts: number;
  total_pincodes: number;
  avg_daily_enrollments: number;
  date_range: {
    start: string;
    end: string;
  };
}

export interface SummaryStats {
  enrollment_by_age: {
    age_0_5: number;
    age_5_17: number;
    age_18_plus: number;
  };
  biometric_by_age: {
    age_5_17: number;
    age_18_plus: number;
  };
  demographic_by_age: {
    age_5_17: number;
    age_18_plus: number;
  };
  top_states: Array<{ state: string; total: number }>;
  bottom_states: Array<{ state: string; total: number }>;
}

// Analytics Types
export interface DigitalDivideResult {
  state: string;
  urban_enrollment: number;
  rural_enrollment: number;
  gap: number;
  gap_percentage: number;
}

export interface DigitalDivideResponse {
  national_gap_percentage: number;
  state_wise_data: DigitalDivideResult[];
  most_equitable_states: string[];
  least_equitable_states: string[];
}

export interface VulnerabilityEntry {
  state: string;
  district: string;
  vulnerability_score: number;
  total_enrollment: number;
  enrollment_rate_proxy: number;
}

export interface VulnerabilityResponse {
  top_vulnerable_districts: VulnerabilityEntry[];
  total_districts_analyzed: number;
  methodology: string;
}

export interface AgeDistributionEntry {
  state: string;
  age_0_5: number;
  age_5_17: number;
  age_18_plus: number;
  total: number;
  age_0_5_pct: number;
  age_5_17_pct: number;
  age_18_plus_pct: number;
}

export interface AgeDistributionResponse {
  data: AgeDistributionEntry[];
  national_totals: {
    age_0_5: number;
    age_5_17: number;
    age_18_plus: number;
    total: number;
  };
}

export interface StateRanking {
  rank: number;
  state: string;
  total_enrollment: number;
  total_biometric: number;
  total_demographic: number;
  combined_score: number;
}

export interface StateRankingsResponse {
  rankings: StateRanking[];
  methodology: string;
}

// Geographic Types
export interface StateEnrollment {
  state: string;
  total_enrollment: number;
  enrollment_age_0_5: number;
  enrollment_age_5_17: number;
  enrollment_age_18_plus: number;
  total_biometric: number;
  total_demographic: number;
  district_count: number;
}

export interface DistrictEnrollment {
  state: string;
  district: string;
  total_enrollment: number;
  enrollment_age_0_5: number;
  enrollment_age_5_17: number;
  enrollment_age_18_plus: number;
  pincode_count: number;
}

export interface Hotspot {
  state: string;
  district: string;
  total_enrollment: number;
  enrollment_density: number;
  z_score: number;
  type: "hotspot" | "coldspot";
}

export interface HotspotsResponse {
  hotspots: Hotspot[];
  coldspots: Hotspot[];
  mean_density: number;
  std_density: number;
  methodology: string;
}

export interface MapDataPoint {
  id: string;
  state: string;
  value: number;
  enrollment: number;
  biometric: number;
  demographic: number;
  districts: number;
}

// Temporal Types
export interface DailyTrend {
  date: string;
  total_enrollment: number;
  age_0_5: number;
  age_5_17: number;
  age_18_plus: number;
}

export interface WeeklyPattern {
  day_of_week: string;
  day_number: number;
  total_enrollment: number;
  average_enrollment: number;
}

export interface TemporalSummary {
  total_days: number;
  peak_day: {
    date: string;
    enrollment: number;
  } | null;
  lowest_day: {
    date: string;
    enrollment: number;
  } | null;
  trend_direction: string;
  average_daily: number;
  std_deviation: number;
}

// AI Insights Types
export interface InsightResponse {
  insight: string;
  confidence: number | null;
  sources: string[] | null;
  recommendations: string[] | null;
  agent_used: string | null;
  tools_used: string[];
}

export interface AgentInfo {
  id: string;
  name: string;
  description: string;
}

export interface AutoInsightsResponse {
  key_findings: string[];
  trends: string[];
  recommendations: string[];
  executive_summary: string;
}

export interface PolicyRecommendation {
  priority: "HIGH" | "MEDIUM" | "LOW";
  category: string;
  title: string;
  description: string;
  expected_impact: string;
  timeline: string;
}

// Forecasting Types
export interface ForecastPoint {
  date: string;
  predicted_value: number;
  lower_bound: number;
  upper_bound: number;
}

export interface ForecastResponse {
  forecasts: ForecastPoint[];
  model_info: Record<string, unknown>;
  historical_data: Array<{ date: string; value: number }>;
}

export interface AtRiskDistrict {
  state: string;
  district: string;
  current_enrollment: number;
  predicted_enrollment: number;
  risk_level: "HIGH" | "MEDIUM" | "LOW";
  risk_score: number;
}

export interface AtRiskResponse {
  at_risk_districts: AtRiskDistrict[];
  total_at_risk: number;
  methodology: string;
}
