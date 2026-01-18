"""
Pydantic models for API responses
"""
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import date


# ============== Dashboard Models ==============

class KPIResponse(BaseModel):
    """Dashboard KPI metrics"""
    total_enrollments: int
    total_biometric_verifications: int
    total_demographic_verifications: int
    total_states: int
    total_districts: int
    total_pincodes: int
    avg_daily_enrollments: float
    date_range: Dict[str, str]


class SummaryStats(BaseModel):
    """Quick summary statistics"""
    enrollment_by_age: Dict[str, int]
    biometric_by_age: Dict[str, int]
    demographic_by_age: Dict[str, int]
    top_states: List[Dict[str, Any]]
    bottom_states: List[Dict[str, Any]]


# ============== Analytics Models ==============

class DigitalDivideResult(BaseModel):
    """Urban vs Rural digital divide analysis"""
    state: str
    urban_enrollment: int
    rural_enrollment: int
    gap: int
    gap_percentage: float


class DigitalDivideResponse(BaseModel):
    """Full digital divide analysis response"""
    national_gap_percentage: float
    state_wise_data: List[DigitalDivideResult]
    most_equitable_states: List[str]
    least_equitable_states: List[str]


class VulnerabilityEntry(BaseModel):
    """District vulnerability entry"""
    state: str
    district: str
    vulnerability_score: float
    total_enrollment: int
    enrollment_rate_proxy: float


class VulnerabilityResponse(BaseModel):
    """Vulnerability index response"""
    top_vulnerable_districts: List[VulnerabilityEntry]
    total_districts_analyzed: int
    methodology: str


class AgeDistributionEntry(BaseModel):
    """Age distribution by state"""
    state: str
    age_0_5: int
    age_5_17: int
    age_18_plus: int
    total: int
    age_0_5_pct: float
    age_5_17_pct: float
    age_18_plus_pct: float


class AgeDistributionResponse(BaseModel):
    """Age distribution response"""
    data: List[AgeDistributionEntry]
    national_totals: Dict[str, Any]


class StateRanking(BaseModel):
    """State ranking entry"""
    rank: int
    state: str
    total_enrollment: int
    total_biometric: int
    total_demographic: int
    combined_score: int


class StateRankingsResponse(BaseModel):
    """State rankings response"""
    rankings: List[StateRanking]
    methodology: str


# ============== Geographic Models ==============

class StateEnrollment(BaseModel):
    """State-level enrollment data"""
    state: str
    total_enrollment: int
    enrollment_age_0_5: int
    enrollment_age_5_17: int
    enrollment_age_18_plus: int
    total_biometric: int
    total_demographic: int
    district_count: int


class DistrictEnrollment(BaseModel):
    """District-level enrollment data"""
    state: str
    district: str
    total_enrollment: int
    enrollment_age_0_5: int
    enrollment_age_5_17: int
    enrollment_age_18_plus: int
    pincode_count: int


class GeographicResponse(BaseModel):
    """Geographic analysis response"""
    data: List[Dict[str, Any]]
    total_count: int


# ============== Temporal Models ==============

class DailyTrend(BaseModel):
    """Daily trend data point"""
    date: str
    total_enrollment: int
    age_0_5: int
    age_5_17: int
    age_18_plus: int


class WeeklyPattern(BaseModel):
    """Weekly pattern data"""
    day_of_week: str
    day_number: int
    total_enrollment: int
    average_enrollment: float


class TemporalResponse(BaseModel):
    """Temporal analysis response"""
    daily_trends: Optional[List[DailyTrend]] = None
    weekly_patterns: Optional[List[WeeklyPattern]] = None
    monthly_totals: Optional[Dict[str, int]] = None


# ============== AI Insights Models ==============

class InsightQuery(BaseModel):
    """Query for AI insights"""
    question: str
    context: Optional[str] = None


class InsightResponse(BaseModel):
    """AI-generated insight response"""
    insight: str
    confidence: Optional[float] = None
    sources: Optional[List[str]] = None
    recommendations: Optional[List[str]] = None


class AutoInsightsResponse(BaseModel):
    """Auto-generated insights"""
    key_findings: List[str]
    trends: List[str]
    recommendations: List[str]
    executive_summary: str


# ============== Forecasting Models ==============

class ForecastPoint(BaseModel):
    """Single forecast data point"""
    date: str
    predicted_value: float
    lower_bound: float
    upper_bound: float


class ForecastResponse(BaseModel):
    """Forecast response"""
    forecasts: List[ForecastPoint]
    model_info: Dict[str, Any]
    historical_data: List[Dict[str, Any]]


class AtRiskDistrict(BaseModel):
    """At-risk district entry"""
    state: str
    district: str
    current_enrollment: int
    predicted_enrollment: int
    risk_level: str
    risk_score: float


class AtRiskResponse(BaseModel):
    """At-risk districts response"""
    at_risk_districts: List[AtRiskDistrict]
    total_at_risk: int
    methodology: str
