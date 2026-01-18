"""
Analytics Service
Core analytics and insights generation for Aadhaar data
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from .data_loader import get_data_loader
import logging

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Service for generating analytics and insights from Aadhaar data"""
    
    def __init__(self):
        self.data_loader = get_data_loader()
    
    def get_dashboard_kpis(self) -> Dict[str, Any]:
        """Generate dashboard KPIs"""
        enrollment_df = self.data_loader.get_enrollment_data()
        biometric_df = self.data_loader.get_biometric_data()
        demographic_df = self.data_loader.get_demographic_data()
        
        # Calculate totals
        total_enrollments = 0
        if not enrollment_df.empty:
            total_enrollments = int(
                enrollment_df['age_0_5'].sum() + 
                enrollment_df['age_5_17'].sum() + 
                enrollment_df['age_18_greater'].sum()
            )
        
        total_biometric = 0
        if not biometric_df.empty:
            total_biometric = int(
                biometric_df['bio_age_5_17'].sum() + 
                biometric_df['bio_age_17_'].sum()
            )
        
        total_demographic = 0
        if not demographic_df.empty:
            total_demographic = int(
                demographic_df['demo_age_5_17'].sum() + 
                demographic_df['demo_age_17_'].sum()
            )
        
        # Get unique counts
        states = set()
        districts = set()
        pincodes = set()
        
        for df in [enrollment_df, biometric_df, demographic_df]:
            if not df.empty:
                if 'state' in df.columns:
                    states.update(df['state'].dropna().unique())
                if 'district' in df.columns:
                    districts.update(df['district'].dropna().unique())
                if 'pincode' in df.columns:
                    pincodes.update(df['pincode'].dropna().unique())
        
        # Calculate daily average
        avg_daily = 0
        if not enrollment_df.empty and 'date' in enrollment_df.columns:
            daily_totals = enrollment_df.groupby('date').agg({
                'age_0_5': 'sum',
                'age_5_17': 'sum',
                'age_18_greater': 'sum'
            }).sum(axis=1)
            avg_daily = float(daily_totals.mean()) if len(daily_totals) > 0 else 0
        
        # Get date range
        date_range = {"start": "N/A", "end": "N/A"}
        if not enrollment_df.empty and 'date' in enrollment_df.columns:
            valid_dates = enrollment_df['date'].dropna()
            if len(valid_dates) > 0:
                date_range = {
                    "start": str(valid_dates.min().date()),
                    "end": str(valid_dates.max().date())
                }
        
        return {
            "total_enrollments": total_enrollments,
            "total_biometric_verifications": total_biometric,
            "total_demographic_verifications": total_demographic,
            "total_states": len(states),
            "total_districts": len(districts),
            "total_pincodes": len(pincodes),
            "avg_daily_enrollments": round(avg_daily, 2),
            "date_range": date_range
        }
    
    def get_summary_stats(self) -> Dict[str, Any]:
        """Get summary statistics"""
        enrollment_df = self.data_loader.get_enrollment_data()
        biometric_df = self.data_loader.get_biometric_data()
        demographic_df = self.data_loader.get_demographic_data()
        
        # Enrollment by age
        enrollment_by_age = {
            "age_0_5": int(enrollment_df['age_0_5'].sum()) if not enrollment_df.empty else 0,
            "age_5_17": int(enrollment_df['age_5_17'].sum()) if not enrollment_df.empty else 0,
            "age_18_plus": int(enrollment_df['age_18_greater'].sum()) if not enrollment_df.empty else 0
        }
        
        # Biometric by age
        biometric_by_age = {
            "age_5_17": int(biometric_df['bio_age_5_17'].sum()) if not biometric_df.empty else 0,
            "age_18_plus": int(biometric_df['bio_age_17_'].sum()) if not biometric_df.empty else 0
        }
        
        # Demographic by age
        demographic_by_age = {
            "age_5_17": int(demographic_df['demo_age_5_17'].sum()) if not demographic_df.empty else 0,
            "age_18_plus": int(demographic_df['demo_age_17_'].sum()) if not demographic_df.empty else 0
        }
        
        # Top and bottom states
        top_states = []
        bottom_states = []
        
        if not enrollment_df.empty and 'state' in enrollment_df.columns:
            state_totals = enrollment_df.groupby('state').agg({
                'age_0_5': 'sum',
                'age_5_17': 'sum',
                'age_18_greater': 'sum'
            }).reset_index()
            state_totals['total'] = state_totals['age_0_5'] + state_totals['age_5_17'] + state_totals['age_18_greater']
            state_totals = state_totals.sort_values('total', ascending=False)
            
            top_states = state_totals.head(5)[['state', 'total']].to_dict('records')
            bottom_states = state_totals.tail(5)[['state', 'total']].to_dict('records')
        
        return {
            "enrollment_by_age": enrollment_by_age,
            "biometric_by_age": biometric_by_age,
            "demographic_by_age": demographic_by_age,
            "top_states": top_states,
            "bottom_states": bottom_states
        }
    
    def get_digital_divide_analysis(self) -> Dict[str, Any]:
        """
        Analyze digital divide between urban and rural areas
        Uses PIN code patterns as a proxy for urban/rural classification
        """
        enrollment_df = self.data_loader.get_enrollment_data()
        
        if enrollment_df.empty:
            return {
                "national_gap_percentage": 0,
                "state_wise_data": [],
                "most_equitable_states": [],
                "least_equitable_states": []
            }
        
        # Create urban/rural classification based on PIN code patterns
        # This is a simplified heuristic - first digit patterns can indicate metro areas
        enrollment_df = enrollment_df.copy()
        enrollment_df['pincode_str'] = enrollment_df['pincode'].astype(str).str.zfill(6)
        
        # Urban areas tend to have PIN codes starting with certain digits
        # This is a simplified heuristic for demonstration
        metro_prefixes = ['11', '40', '56', '60', '70', '50', '38', '30', '22', '20']
        enrollment_df['is_urban'] = enrollment_df['pincode_str'].str[:2].isin(metro_prefixes)
        
        enrollment_df['total_enrollment'] = (
            enrollment_df['age_0_5'] + 
            enrollment_df['age_5_17'] + 
            enrollment_df['age_18_greater']
        )
        
        # Calculate state-wise urban-rural split
        state_analysis = enrollment_df.groupby(['state', 'is_urban'])['total_enrollment'].sum().unstack(fill_value=0)
        state_analysis.columns = ['rural', 'urban']
        state_analysis = state_analysis.reset_index()
        
        # Calculate gap
        state_analysis['gap'] = state_analysis['urban'] - state_analysis['rural']
        state_analysis['total'] = state_analysis['urban'] + state_analysis['rural']
        state_analysis['gap_percentage'] = (state_analysis['gap'] / state_analysis['total'] * 100).round(2)
        
        # National average
        national_urban = enrollment_df[enrollment_df['is_urban']]['total_enrollment'].sum()
        national_rural = enrollment_df[~enrollment_df['is_urban']]['total_enrollment'].sum()
        national_total = national_urban + national_rural
        national_gap_pct = ((national_urban - national_rural) / national_total * 100) if national_total > 0 else 0
        
        # Sort by gap
        state_analysis = state_analysis.sort_values('gap_percentage')
        
        state_wise_data = []
        for _, row in state_analysis.iterrows():
            state_wise_data.append({
                "state": row['state'],
                "urban_enrollment": int(row['urban']),
                "rural_enrollment": int(row['rural']),
                "gap": int(row['gap']),
                "gap_percentage": float(row['gap_percentage'])
            })
        
        return {
            "national_gap_percentage": round(national_gap_pct, 2),
            "state_wise_data": state_wise_data,
            "most_equitable_states": state_analysis.head(5)['state'].tolist(),
            "least_equitable_states": state_analysis.tail(5)['state'].tolist()
        }
    
    def get_vulnerability_index(self, top_n: int = 20) -> Dict[str, Any]:
        """
        Calculate vulnerability index for districts
        Districts with low enrollment relative to their size are more vulnerable
        """
        enrollment_df = self.data_loader.get_enrollment_data()
        
        if enrollment_df.empty:
            return {
                "top_vulnerable_districts": [],
                "total_districts_analyzed": 0,
                "methodology": "N/A"
            }
        
        # Aggregate by district
        district_stats = enrollment_df.groupby(['state', 'district']).agg({
            'age_0_5': 'sum',
            'age_5_17': 'sum',
            'age_18_greater': 'sum',
            'pincode': 'nunique'
        }).reset_index()
        
        district_stats['total_enrollment'] = (
            district_stats['age_0_5'] + 
            district_stats['age_5_17'] + 
            district_stats['age_18_greater']
        )
        
        # Rename columns
        district_stats = district_stats.rename(columns={'pincode': 'pincode_count'})
        
        # Calculate enrollment rate proxy (enrollment per pincode)
        district_stats['enrollment_per_pincode'] = (
            district_stats['total_enrollment'] / district_stats['pincode_count']
        ).replace([np.inf, -np.inf], 0).fillna(0)
        
        # Normalize scores (0-1 scale, lower = more vulnerable)
        max_rate = district_stats['enrollment_per_pincode'].max()
        if max_rate > 0:
            district_stats['normalized_rate'] = district_stats['enrollment_per_pincode'] / max_rate
        else:
            district_stats['normalized_rate'] = 0
        
        # Vulnerability score = 1 - normalized_rate (higher = more vulnerable)
        district_stats['vulnerability_score'] = (1 - district_stats['normalized_rate']).round(4)
        
        # Get top vulnerable districts
        vulnerable = district_stats.nlargest(top_n, 'vulnerability_score')
        
        top_vulnerable = []
        for _, row in vulnerable.iterrows():
            top_vulnerable.append({
                "state": row['state'],
                "district": row['district'],
                "vulnerability_score": float(row['vulnerability_score']),
                "total_enrollment": int(row['total_enrollment']),
                "enrollment_rate_proxy": round(float(row['enrollment_per_pincode']), 2)
            })
        
        return {
            "top_vulnerable_districts": top_vulnerable,
            "total_districts_analyzed": len(district_stats),
            "methodology": "Vulnerability calculated based on enrollment per pincode ratio. Lower ratios indicate potential coverage gaps."
        }
    
    def get_age_distribution(self) -> Dict[str, Any]:
        """Get age distribution by state"""
        enrollment_df = self.data_loader.get_enrollment_data()
        
        if enrollment_df.empty:
            return {"data": [], "national_totals": {}}
        
        # Aggregate by state
        state_age = enrollment_df.groupby('state').agg({
            'age_0_5': 'sum',
            'age_5_17': 'sum',
            'age_18_greater': 'sum'
        }).reset_index()
        
        state_age['total'] = state_age['age_0_5'] + state_age['age_5_17'] + state_age['age_18_greater']
        
        # Calculate percentages
        state_age['age_0_5_pct'] = (state_age['age_0_5'] / state_age['total'] * 100).round(2)
        state_age['age_5_17_pct'] = (state_age['age_5_17'] / state_age['total'] * 100).round(2)
        state_age['age_18_plus_pct'] = (state_age['age_18_greater'] / state_age['total'] * 100).round(2)
        
        # Sort by total
        state_age = state_age.sort_values('total', ascending=False)
        
        data = []
        for _, row in state_age.iterrows():
            data.append({
                "state": row['state'],
                "age_0_5": int(row['age_0_5']),
                "age_5_17": int(row['age_5_17']),
                "age_18_plus": int(row['age_18_greater']),
                "total": int(row['total']),
                "age_0_5_pct": float(row['age_0_5_pct']),
                "age_5_17_pct": float(row['age_5_17_pct']),
                "age_18_plus_pct": float(row['age_18_plus_pct'])
            })
        
        # National totals
        national_totals = {
            "age_0_5": int(state_age['age_0_5'].sum()),
            "age_5_17": int(state_age['age_5_17'].sum()),
            "age_18_plus": int(state_age['age_18_greater'].sum()),
            "total": int(state_age['total'].sum())
        }
        
        return {
            "data": data,
            "national_totals": national_totals
        }
    
    def get_state_rankings(self) -> Dict[str, Any]:
        """Get state performance rankings"""
        enrollment_df = self.data_loader.get_enrollment_data()
        biometric_df = self.data_loader.get_biometric_data()
        demographic_df = self.data_loader.get_demographic_data()
        
        # Calculate enrollment totals by state
        enrollment_totals = {}
        if not enrollment_df.empty:
            state_enrollment = enrollment_df.groupby('state').agg({
                'age_0_5': 'sum',
                'age_5_17': 'sum',
                'age_18_greater': 'sum'
            })
            enrollment_totals = (state_enrollment.sum(axis=1)).to_dict()
        
        # Calculate biometric totals by state
        biometric_totals = {}
        if not biometric_df.empty:
            state_biometric = biometric_df.groupby('state').agg({
                'bio_age_5_17': 'sum',
                'bio_age_17_': 'sum'
            })
            biometric_totals = (state_biometric.sum(axis=1)).to_dict()
        
        # Calculate demographic totals by state
        demographic_totals = {}
        if not demographic_df.empty:
            state_demographic = demographic_df.groupby('state').agg({
                'demo_age_5_17': 'sum',
                'demo_age_17_': 'sum'
            })
            demographic_totals = (state_demographic.sum(axis=1)).to_dict()
        
        # Combine all states
        all_states = set(enrollment_totals.keys()) | set(biometric_totals.keys()) | set(demographic_totals.keys())
        
        rankings_data = []
        for state in all_states:
            enrollment = enrollment_totals.get(state, 0)
            biometric = biometric_totals.get(state, 0)
            demographic = demographic_totals.get(state, 0)
            combined = enrollment + biometric + demographic
            
            rankings_data.append({
                "state": state,
                "total_enrollment": int(enrollment),
                "total_biometric": int(biometric),
                "total_demographic": int(demographic),
                "combined_score": int(combined)
            })
        
        # Sort by combined score
        rankings_data = sorted(rankings_data, key=lambda x: x['combined_score'], reverse=True)
        
        # Add rank
        for i, item in enumerate(rankings_data):
            item['rank'] = i + 1
        
        return {
            "rankings": rankings_data,
            "methodology": "States ranked by combined score (enrollment + biometric + demographic verifications)"
        }


# Singleton instance
analytics_service = AnalyticsService()


def get_analytics_service() -> AnalyticsService:
    """Get analytics service instance"""
    return analytics_service
