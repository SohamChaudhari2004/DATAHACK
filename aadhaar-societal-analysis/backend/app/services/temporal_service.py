"""
Temporal Analysis Service
Time series analysis and pattern detection for Aadhaar data
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from .data_loader import get_data_loader
import logging

logger = logging.getLogger(__name__)


class TemporalService:
    """Service for temporal pattern analysis"""
    
    def __init__(self):
        self.data_loader = get_data_loader()
    
    def get_daily_trends(self, state: Optional[str] = None) -> Dict[str, Any]:
        """Get daily enrollment trends"""
        enrollment_df = self.data_loader.get_enrollment_data()
        
        if enrollment_df.empty or 'date' not in enrollment_df.columns:
            return {"daily_trends": []}
        
        df = enrollment_df.copy()
        
        # Filter by state if specified
        if state and 'state' in df.columns:
            df = df[df['state'] == state]
        
        # Aggregate by date
        daily = df.groupby('date').agg({
            'age_0_5': 'sum',
            'age_5_17': 'sum',
            'age_18_greater': 'sum'
        }).reset_index()
        
        daily['total'] = daily['age_0_5'] + daily['age_5_17'] + daily['age_18_greater']
        daily = daily.sort_values('date')
        
        trends = []
        for _, row in daily.iterrows():
            trends.append({
                "date": str(row['date'].date()) if pd.notna(row['date']) else "N/A",
                "total_enrollment": int(row['total']),
                "age_0_5": int(row['age_0_5']),
                "age_5_17": int(row['age_5_17']),
                "age_18_plus": int(row['age_18_greater'])
            })
        
        return {"daily_trends": trends}
    
    def get_weekly_patterns(self, state: Optional[str] = None) -> Dict[str, Any]:
        """Get day-of-week enrollment patterns"""
        enrollment_df = self.data_loader.get_enrollment_data()
        
        if enrollment_df.empty or 'date' not in enrollment_df.columns:
            return {"weekly_patterns": []}
        
        df = enrollment_df.copy()
        
        # Filter by state if specified
        if state and 'state' in df.columns:
            df = df[df['state'] == state]
        
        # Add day of week
        df['day_of_week'] = df['date'].dt.day_name()
        df['day_number'] = df['date'].dt.dayofweek
        df['total'] = df['age_0_5'] + df['age_5_17'] + df['age_18_greater']
        
        # Aggregate by day of week
        weekly = df.groupby(['day_of_week', 'day_number']).agg({
            'total': ['sum', 'mean', 'count']
        }).reset_index()
        
        weekly.columns = ['day_of_week', 'day_number', 'total_enrollment', 'avg_enrollment', 'data_points']
        weekly = weekly.sort_values('day_number')
        
        patterns = []
        for _, row in weekly.iterrows():
            patterns.append({
                "day_of_week": row['day_of_week'],
                "day_number": int(row['day_number']),
                "total_enrollment": int(row['total_enrollment']),
                "average_enrollment": round(float(row['avg_enrollment']), 2)
            })
        
        return {"weekly_patterns": patterns}
    
    def get_monthly_totals(self, state: Optional[str] = None) -> Dict[str, Any]:
        """Get monthly enrollment totals"""
        enrollment_df = self.data_loader.get_enrollment_data()
        
        if enrollment_df.empty or 'date' not in enrollment_df.columns:
            return {"monthly_totals": {}}
        
        df = enrollment_df.copy()
        
        # Filter by state if specified
        if state and 'state' in df.columns:
            df = df[df['state'] == state]
        
        # Add month
        df['month'] = df['date'].dt.to_period('M')
        df['total'] = df['age_0_5'] + df['age_5_17'] + df['age_18_greater']
        
        # Aggregate by month
        monthly = df.groupby('month')['total'].sum()
        
        monthly_data = {}
        for period, total in monthly.items():
            monthly_data[str(period)] = int(total)
        
        return {"monthly_totals": monthly_data}
    
    def get_state_temporal_comparison(self, states: Optional[List[str]] = None) -> Dict[str, Any]:
        """Compare temporal patterns across states"""
        enrollment_df = self.data_loader.get_enrollment_data()
        
        if enrollment_df.empty:
            return {"state_comparison": []}
        
        df = enrollment_df.copy()
        
        # Filter states if specified
        if states and 'state' in df.columns:
            df = df[df['state'].isin(states)]
        
        df['total'] = df['age_0_5'] + df['age_5_17'] + df['age_18_greater']
        
        # Get daily trends per state
        state_daily = df.groupby(['date', 'state'])['total'].sum().unstack(fill_value=0)
        
        comparison = []
        for col in state_daily.columns:
            state_data = {
                "state": col,
                "daily_totals": []
            }
            for date_idx, value in state_daily[col].items():
                state_data["daily_totals"].append({
                    "date": str(date_idx.date()) if pd.notna(date_idx) else "N/A",
                    "enrollment": int(value)
                })
            comparison.append(state_data)
        
        return {"state_comparison": comparison}
    
    def get_temporal_summary(self) -> Dict[str, Any]:
        """Get comprehensive temporal summary"""
        enrollment_df = self.data_loader.get_enrollment_data()
        
        if enrollment_df.empty or 'date' not in enrollment_df.columns:
            return {
                "total_days": 0,
                "peak_day": None,
                "lowest_day": None,
                "trend_direction": "unknown"
            }
        
        df = enrollment_df.copy()
        df['total'] = df['age_0_5'] + df['age_5_17'] + df['age_18_greater']
        
        daily = df.groupby('date')['total'].sum().sort_index()
        
        # Find peak and lowest days
        peak_idx = daily.idxmax()
        lowest_idx = daily.idxmin()
        
        # Calculate trend (simple linear regression)
        if len(daily) > 1:
            x = np.arange(len(daily))
            y = daily.values
            slope = np.polyfit(x, y, 1)[0]
            trend = "increasing" if slope > 0 else "decreasing"
        else:
            trend = "insufficient_data"
        
        return {
            "total_days": len(daily),
            "peak_day": {
                "date": str(peak_idx.date()) if pd.notna(peak_idx) else "N/A",
                "enrollment": int(daily[peak_idx])
            },
            "lowest_day": {
                "date": str(lowest_idx.date()) if pd.notna(lowest_idx) else "N/A", 
                "enrollment": int(daily[lowest_idx])
            },
            "trend_direction": trend,
            "average_daily": round(float(daily.mean()), 2),
            "std_deviation": round(float(daily.std()), 2)
        }


# Singleton instance
temporal_service = TemporalService()


def get_temporal_service() -> TemporalService:
    """Get temporal service instance"""
    return temporal_service
