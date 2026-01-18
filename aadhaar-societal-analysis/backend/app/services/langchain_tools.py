"""
LangChain Tools for Aadhaar Data Analysis
Custom tools that agents can use to analyze the dataset
"""
from typing import Optional, Type
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
import sys
import os

# Add parent directory to path to ensure all backend modules are accessible
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from app.services.data_loader import get_data_loader
from app.services.analytics_service import get_analytics_service
from app.services.geographic_service import get_geographic_service
from app.services.temporal_service import get_temporal_service
from app.services.forecast_service import get_forecast_service


class EmptyInput(BaseModel):
    """Empty input schema for tools that don't require input"""
    pass


class StateInput(BaseModel):
    """Input schema for state-based queries"""
    state: Optional[str] = Field(default=None, description="Name of the state to filter by (optional)")


class TopNInput(BaseModel):
    """Input schema for top-N queries"""
    top_n: int = Field(default=10, description="Number of results to return")


class GetKPIsTool(BaseTool):
    """Tool to get dashboard KPIs"""
    name: str = "get_kpis"
    description: str = """Get key performance indicators including:
    - Total enrollments, biometric verifications, demographic verifications
    - Number of states, districts, pincodes covered
    - Average daily enrollments
    - Date range of data
    Use this for high-level overview questions."""
    args_schema: Type[BaseModel] = EmptyInput
    
    def _run(self) -> str:
        analytics = get_analytics_service()
        kpis = analytics.get_dashboard_kpis()
        return f"""KPIs:
- Total Enrollments: {kpis['total_enrollments']:,}
- Biometric Verifications: {kpis['total_biometric_verifications']:,}
- Demographic Verifications: {kpis['total_demographic_verifications']:,}
- States Covered: {kpis['total_states']}
- Districts Covered: {kpis['total_districts']}
- PIN Codes: {kpis['total_pincodes']}
- Avg Daily Enrollments: {kpis['avg_daily_enrollments']:,.0f}
- Date Range: {kpis['date_range']['start']} to {kpis['date_range']['end']}"""


class GetDigitalDivideTool(BaseTool):
    """Tool to analyze digital divide"""
    name: str = "get_digital_divide"
    description: str = """Analyze the digital divide between urban and rural areas.
    Returns national gap percentage, state-wise analysis, most equitable and least equitable states.
    Use this for questions about urban-rural gaps, equity, or regional disparities."""
    args_schema: Type[BaseModel] = EmptyInput
    
    def _run(self) -> str:
        analytics = get_analytics_service()
        divide = analytics.get_digital_divide_analysis()
        
        gap_dir = "Urban leads" if divide['national_gap_percentage'] > 0 else "Rural leads"
        
        return f"""Digital Divide Analysis:
- National Gap: {abs(divide['national_gap_percentage']):.1f}% ({gap_dir})
- Most Equitable States: {', '.join(divide['most_equitable_states'][:5])}
- Least Equitable States: {', '.join(divide['least_equitable_states'][:5])}

State-wise breakdown (top 10):
""" + "\n".join([f"  - {s['state']}: Urban {s['urban_enrollment']:,}, Rural {s['rural_enrollment']:,}, Gap {s['gap_percentage']:.1f}%" 
                 for s in divide['state_wise_data'][:10]])


class GetVulnerableDistrictsTool(BaseTool):
    """Tool to identify vulnerable districts"""
    name: str = "get_vulnerable_districts"
    description: str = """Identify districts with low enrollment rates that need intervention.
    Returns vulnerability scores based on enrollment per pincode ratio.
    Use this for questions about at-risk areas, underserved regions, or where to focus resources."""
    args_schema: Type[BaseModel] = TopNInput
    
    def _run(self, top_n: int = 10) -> str:
        analytics = get_analytics_service()
        vuln = analytics.get_vulnerability_index(top_n=top_n)
        
        result = f"Vulnerable Districts ({vuln['total_districts_analyzed']} analyzed):\n"
        result += f"Methodology: {vuln['methodology']}\n\n"
        
        for i, d in enumerate(vuln['top_vulnerable_districts'], 1):
            result += f"{i}. {d['district']} ({d['state']}) - Score: {d['vulnerability_score']:.2f}, Enrollment: {d['total_enrollment']:,}\n"
        
        return result


class GetAgeDistributionTool(BaseTool):
    """Tool to analyze age distribution"""
    name: str = "get_age_distribution"
    description: str = """Get enrollment breakdown by age groups (0-5, 5-17, 18+).
    Returns national totals and state-wise distribution.
    Use for questions about demographics, child enrollment, or age-based patterns."""
    args_schema: Type[BaseModel] = EmptyInput
    
    def _run(self) -> str:
        analytics = get_analytics_service()
        age = analytics.get_age_distribution()
        
        totals = age['national_totals']
        total_all = totals['total']
        
        result = f"""National Age Distribution:
- Age 0-5: {totals['age_0_5']:,} ({totals['age_0_5']/total_all*100:.1f}%)
- Age 5-17: {totals['age_5_17']:,} ({totals['age_5_17']/total_all*100:.1f}%)
- Age 18+: {totals['age_18_plus']:,} ({totals['age_18_plus']/total_all*100:.1f}%)
- Total: {total_all:,}

Top 10 States by Enrollment:
"""
        for state in age['data'][:10]:
            result += f"  - {state['state']}: {state['total']:,} (0-5: {state['age_0_5_pct']:.1f}%, 5-17: {state['age_5_17_pct']:.1f}%, 18+: {state['age_18_plus_pct']:.1f}%)\n"
        
        return result


class GetStateRankingsTool(BaseTool):
    """Tool to get state performance rankings"""
    name: str = "get_state_rankings"
    description: str = """Get state rankings based on enrollment and verification performance.
    Returns ranked list with enrollment, biometric, and demographic counts.
    Use for questions about best/worst performing states or comparative analysis."""
    args_schema: Type[BaseModel] = EmptyInput
    
    def _run(self) -> str:
        analytics = get_analytics_service()
        rankings = analytics.get_state_rankings()
        
        result = "State Rankings (by combined score):\n\n"
        for r in rankings['rankings'][:15]:
            result += f"{r['rank']}. {r['state']}: Enrollment {r['total_enrollment']:,}, Biometric {r['total_biometric']:,}, Demographic {r['total_demographic']:,}\n"
        
        return result


class GetHotspotsTool(BaseTool):
    """Tool to identify enrollment hotspots and coldspots"""
    name: str = "get_hotspots"
    description: str = """Identify areas with high (hotspots) and low (coldspots) enrollment density.
    Uses z-score analysis to detect outliers.
    Use for geographic concentration patterns or regional analysis."""
    args_schema: Type[BaseModel] = TopNInput
    
    def _run(self, top_n: int = 10) -> str:
        geo = get_geographic_service()
        spots = geo.get_hotspots(top_n=top_n)
        
        result = f"Enrollment Density Analysis (Mean: {spots['mean_density']:.1f}, StdDev: {spots['std_density']:.1f})\n\n"
        
        result += "HOTSPOTS (High Density):\n"
        for h in spots['hotspots'][:5]:
            result += f"  - {h['district']} ({h['state']}): Density {h['enrollment_density']:.1f}, Z-score {h['z_score']:.2f}\n"
        
        result += "\nCOLDSPOTS (Low Density):\n"
        for c in spots['coldspots'][:5]:
            result += f"  - {c['district']} ({c['state']}): Density {c['enrollment_density']:.1f}, Z-score {c['z_score']:.2f}\n"
        
        return result


class GetDailyTrendsTool(BaseTool):
    """Tool to analyze daily enrollment trends"""
    name: str = "get_daily_trends"
    description: str = """Get daily enrollment trends and temporal patterns.
    Can be filtered by state. Returns daily totals and trend direction.
    Use for questions about time-based patterns, peak days, or temporal analysis."""
    args_schema: Type[BaseModel] = StateInput
    
    def _run(self, state: Optional[str] = None) -> str:
        temporal = get_temporal_service()
        trends = temporal.get_daily_trends(state=state)
        summary = temporal.get_temporal_summary()
        
        result = f"""Temporal Analysis{f' for {state}' if state else ' (National)'}:
- Total Days: {summary['total_days']}
- Average Daily: {summary['average_daily']:,.0f}
- Trend Direction: {summary['trend_direction']}
- Peak Day: {summary['peak_day']['date'] if summary['peak_day'] else 'N/A'} ({summary['peak_day']['enrollment']:,} enrollments)
- Lowest Day: {summary['lowest_day']['date'] if summary['lowest_day'] else 'N/A'} ({summary['lowest_day']['enrollment']:,} enrollments)

Recent Daily Trends:
"""
        for d in trends['daily_trends'][-10:]:
            result += f"  - {d['date']}: {d['total_enrollment']:,}\n"
        
        return result


class GetWeeklyPatternsTool(BaseTool):
    """Tool to analyze day-of-week patterns"""
    name: str = "get_weekly_patterns"
    description: str = """Analyze enrollment patterns by day of the week.
    Returns total and average enrollment for each day.
    Use for questions about weekday vs weekend patterns or scheduling insights."""
    args_schema: Type[BaseModel] = StateInput
    
    def _run(self, state: Optional[str] = None) -> str:
        temporal = get_temporal_service()
        patterns = temporal.get_weekly_patterns(state=state)
        
        result = f"Weekly Patterns{f' for {state}' if state else ' (National)'}:\n\n"
        for p in patterns['weekly_patterns']:
            result += f"  - {p['day_of_week']}: Total {p['total_enrollment']:,}, Avg {p['average_enrollment']:,.0f}\n"
        
        return result


class GetForecastTool(BaseTool):
    """Tool to get enrollment forecasts"""
    name: str = "get_forecast"
    description: str = """Generate enrollment predictions for upcoming days.
    Uses time series forecasting to predict future enrollment.
    Use for questions about future trends, predictions, or projections."""
    args_schema: Type[BaseModel] = StateInput
    
    def _run(self, state: Optional[str] = None) -> str:
        forecast = get_forecast_service()
        result = forecast.get_enrollment_forecast(periods=14, state=state)
        
        output = f"14-Day Forecast{f' for {state}' if state else ' (National)'}:\n"
        output += f"Model: {result['model_info'].get('model', 'Unknown')}\n\n"
        
        for f in result['forecasts'][:14]:
            output += f"  - {f['date']}: {f['predicted_value']:,.0f} (±{(f['upper_bound']-f['lower_bound'])/2:,.0f})\n"
        
        return output


class GetAtRiskDistrictsTool(BaseTool):
    """Tool to identify at-risk districts"""
    name: str = "get_at_risk_districts"
    description: str = """Identify districts at risk of falling behind enrollment targets.
    Uses current enrollment rate to predict which areas need intervention.
    Use for risk assessment or resource allocation questions."""
    args_schema: Type[BaseModel] = TopNInput
    
    def _run(self, top_n: int = 10) -> str:
        forecast = get_forecast_service()
        risk = forecast.get_at_risk_districts(threshold_percentile=25)
        
        result = f"At-Risk Districts ({risk['total_at_risk']} identified):\n\n"
        
        for d in risk['at_risk_districts'][:top_n]:
            result += f"  - {d['district']} ({d['state']}): {d['risk_level']} risk, Current: {d['current_enrollment']:,}, Predicted: {d['predicted_enrollment']:,}\n"
        
        return result


def get_all_tools():
    """Return all available analysis tools"""
    return [
        GetKPIsTool(),
        GetDigitalDivideTool(),
        GetVulnerableDistrictsTool(),
        GetAgeDistributionTool(),
        GetStateRankingsTool(),
        GetHotspotsTool(),
        GetDailyTrendsTool(),
        GetWeeklyPatternsTool(),
        GetForecastTool(),
        GetAtRiskDistrictsTool(),
    ]
