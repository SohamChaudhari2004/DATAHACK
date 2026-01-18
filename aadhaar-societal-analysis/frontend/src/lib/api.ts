import axios from "axios";
import type {
  KPIResponse,
  SummaryStats,
  DigitalDivideResponse,
  VulnerabilityResponse,
  AgeDistributionResponse,
  StateRankingsResponse,
  HotspotsResponse,
  MapDataPoint,
  DailyTrend,
  WeeklyPattern,
  TemporalSummary,
  InsightResponse,
  AutoInsightsResponse,
  PolicyRecommendation,
  ForecastResponse,
  AtRiskResponse,
  StateEnrollment,
  DistrictEnrollment,
} from "@/types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Dashboard API
export const dashboardApi = {
  getKPIs: async (): Promise<KPIResponse> => {
    const { data } = await api.get("/api/dashboard/kpis");
    return data;
  },

  getSummary: async (): Promise<SummaryStats> => {
    const { data } = await api.get("/api/dashboard/summary");
    return data;
  },
};

// Analytics API
export const analyticsApi = {
  getDigitalDivide: async (): Promise<DigitalDivideResponse> => {
    const { data } = await api.get("/api/analytics/digital-divide");
    return data;
  },

  getVulnerabilityIndex: async (topN = 20): Promise<VulnerabilityResponse> => {
    const { data } = await api.get(`/api/analytics/vulnerability-index?top_n=${topN}`);
    return data;
  },

  getAgeDistribution: async (): Promise<AgeDistributionResponse> => {
    const { data } = await api.get("/api/analytics/age-distribution");
    return data;
  },

  getStateRankings: async (): Promise<StateRankingsResponse> => {
    const { data } = await api.get("/api/analytics/state-rankings");
    return data;
  },
};

// Geographic API
export const geographicApi = {
  getStateEnrollment: async (): Promise<{ data: StateEnrollment[]; total_count: number }> => {
    const { data } = await api.get("/api/geographic/state-enrollment");
    return data;
  },

  getDistrictEnrollment: async (state?: string): Promise<{ data: DistrictEnrollment[]; total_count: number }> => {
    const url = state
      ? `/api/geographic/district-enrollment?state=${encodeURIComponent(state)}`
      : "/api/geographic/district-enrollment";
    const { data } = await api.get(url);
    return data;
  },

  getHotspots: async (topN = 20): Promise<HotspotsResponse> => {
    const { data } = await api.get(`/api/geographic/hotspots?top_n=${topN}`);
    return data;
  },

  getMapData: async (): Promise<{ map_data: MapDataPoint[] }> => {
    const { data } = await api.get("/api/geographic/map-data");
    return data;
  },
};

// Temporal API
export const temporalApi = {
  getDailyTrends: async (state?: string): Promise<{ daily_trends: DailyTrend[] }> => {
    const url = state
      ? `/api/temporal/daily-trend?state=${encodeURIComponent(state)}`
      : "/api/temporal/daily-trend";
    const { data } = await api.get(url);
    return data;
  },

  getWeeklyPatterns: async (state?: string): Promise<{ weekly_patterns: WeeklyPattern[] }> => {
    const url = state
      ? `/api/temporal/weekly-pattern?state=${encodeURIComponent(state)}`
      : "/api/temporal/weekly-pattern";
    const { data } = await api.get(url);
    return data;
  },

  getSummary: async (): Promise<TemporalSummary> => {
    const { data } = await api.get("/api/temporal/summary");
    return data;
  },
};

// AI Insights API
export const insightsApi = {
  query: async (
    question: string,
    context?: string,
    agentType?: string
  ): Promise<InsightResponse> => {
    const { data } = await api.post("/api/insights/query", {
      question,
      context,
      agent_type: agentType,
    });
    return data;
  },

  getAutoInsights: async (): Promise<AutoInsightsResponse> => {
    const { data } = await api.get("/api/insights/auto-generate");
    return data;
  },

  getRecommendations: async (): Promise<{ recommendations: PolicyRecommendation[] }> => {
    const { data } = await api.get("/api/insights/recommendations");
    return data;
  },

  getAgents: async (): Promise<{ id: string; name: string; description: string }[]> => {
    const { data } = await api.get("/api/insights/agents");
    return data;
  },
};

// Forecasting API
export const forecastApi = {
  getEnrollmentForecast: async (periods = 30, state?: string): Promise<ForecastResponse> => {
    const url = state
      ? `/api/forecast/enrollment?periods=${periods}&state=${encodeURIComponent(state)}`
      : `/api/forecast/enrollment?periods=${periods}`;
    const { data } = await api.get(url);
    return data;
  },

  getAtRiskDistricts: async (threshold = 25): Promise<AtRiskResponse> => {
    const { data } = await api.get(`/api/forecast/at-risk?threshold=${threshold}`);
    return data;
  },
};

// Utility APIs
export const utilityApi = {
  getStates: async (): Promise<{ states: string[]; count: number }> => {
    const { data } = await api.get("/api/states");
    return data;
  },

  getDistricts: async (state: string): Promise<{ state: string; districts: string[]; count: number }> => {
    const { data } = await api.get(`/api/districts/${encodeURIComponent(state)}`);
    return data;
  },

  healthCheck: async (): Promise<{ status: string }> => {
    const { data } = await api.get("/api/dashboard/health");
    return data;
  },
};

export default api;
