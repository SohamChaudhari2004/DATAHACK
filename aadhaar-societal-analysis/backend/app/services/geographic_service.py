"""
Geographic Analysis Service
Geospatial analysis and mapping for Aadhaar data
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from .data_loader import get_data_loader
import logging

logger = logging.getLogger(__name__)


class GeographicService:
    """Service for geographic analysis"""
    
    def __init__(self):
        self.data_loader = get_data_loader()
    
    def get_state_enrollment(self) -> Dict[str, Any]:
        """Get state-wise enrollment data for map visualization"""
        enrollment_df = self.data_loader.get_enrollment_data()
        biometric_df = self.data_loader.get_biometric_data()
        demographic_df = self.data_loader.get_demographic_data()
        
        if enrollment_df.empty:
            return {"data": [], "total_count": 0}
        
        # Aggregate enrollment by state
        state_enrollment = enrollment_df.groupby('state').agg({
            'age_0_5': 'sum',
            'age_5_17': 'sum',
            'age_18_greater': 'sum',
            'district': 'nunique'
        }).reset_index()
        
        state_enrollment['total_enrollment'] = (
            state_enrollment['age_0_5'] + 
            state_enrollment['age_5_17'] + 
            state_enrollment['age_18_greater']
        )
        state_enrollment = state_enrollment.rename(columns={'district': 'district_count'})
        
        # Add biometric totals
        biometric_by_state = {}
        if not biometric_df.empty:
            bio_agg = biometric_df.groupby('state').agg({
                'bio_age_5_17': 'sum',
                'bio_age_17_': 'sum'
            })
            biometric_by_state = (bio_agg.sum(axis=1)).to_dict()
        
        # Add demographic totals
        demographic_by_state = {}
        if not demographic_df.empty:
            demo_agg = demographic_df.groupby('state').agg({
                'demo_age_5_17': 'sum',
                'demo_age_17_': 'sum'
            })
            demographic_by_state = (demo_agg.sum(axis=1)).to_dict()
        
        data = []
        for _, row in state_enrollment.iterrows():
            state_name = row['state']
            data.append({
                "state": state_name,
                "total_enrollment": int(row['total_enrollment']),
                "enrollment_age_0_5": int(row['age_0_5']),
                "enrollment_age_5_17": int(row['age_5_17']),
                "enrollment_age_18_plus": int(row['age_18_greater']),
                "total_biometric": int(biometric_by_state.get(state_name, 0)),
                "total_demographic": int(demographic_by_state.get(state_name, 0)),
                "district_count": int(row['district_count'])
            })
        
        # Sort by total enrollment
        data = sorted(data, key=lambda x: x['total_enrollment'], reverse=True)
        
        return {"data": data, "total_count": len(data)}
    
    def get_district_enrollment(self, state: Optional[str] = None) -> Dict[str, Any]:
        """Get district-wise enrollment data"""
        enrollment_df = self.data_loader.get_enrollment_data()
        
        if enrollment_df.empty:
            return {"data": [], "total_count": 0}
        
        df = enrollment_df.copy()
        
        # Filter by state if specified
        if state:
            df = df[df['state'] == state]
        
        # Aggregate by district
        district_enrollment = df.groupby(['state', 'district']).agg({
            'age_0_5': 'sum',
            'age_5_17': 'sum',
            'age_18_greater': 'sum',
            'pincode': 'nunique'
        }).reset_index()
        
        district_enrollment['total_enrollment'] = (
            district_enrollment['age_0_5'] + 
            district_enrollment['age_5_17'] + 
            district_enrollment['age_18_greater']
        )
        district_enrollment = district_enrollment.rename(columns={'pincode': 'pincode_count'})
        
        # Sort by total enrollment
        district_enrollment = district_enrollment.sort_values('total_enrollment', ascending=False)
        
        data = []
        for _, row in district_enrollment.iterrows():
            data.append({
                "state": row['state'],
                "district": row['district'],
                "total_enrollment": int(row['total_enrollment']),
                "enrollment_age_0_5": int(row['age_0_5']),
                "enrollment_age_5_17": int(row['age_5_17']),
                "enrollment_age_18_plus": int(row['age_18_greater']),
                "pincode_count": int(row['pincode_count'])
            })
        
        return {"data": data, "total_count": len(data)}
    
    def get_hotspots(self, top_n: int = 20) -> Dict[str, Any]:
        """Identify enrollment hotspots and coldspots"""
        enrollment_df = self.data_loader.get_enrollment_data()
        
        if enrollment_df.empty:
            return {"hotspots": [], "coldspots": [], "methodology": ""}
        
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
        
        # Calculate enrollment density
        district_stats['enrollment_density'] = (
            district_stats['total_enrollment'] / district_stats['pincode']
        ).replace([np.inf, -np.inf], 0).fillna(0)
        
        # Z-score for identifying outliers
        mean_density = district_stats['enrollment_density'].mean()
        std_density = district_stats['enrollment_density'].std()
        
        if std_density > 0:
            district_stats['z_score'] = (
                (district_stats['enrollment_density'] - mean_density) / std_density
            )
        else:
            district_stats['z_score'] = 0
        
        # Hotspots: High positive z-score
        hotspots_df = district_stats.nlargest(top_n, 'enrollment_density')
        coldspots_df = district_stats.nsmallest(top_n, 'enrollment_density')
        
        hotspots = []
        for _, row in hotspots_df.iterrows():
            hotspots.append({
                "state": row['state'],
                "district": row['district'],
                "total_enrollment": int(row['total_enrollment']),
                "enrollment_density": round(float(row['enrollment_density']), 2),
                "z_score": round(float(row['z_score']), 2),
                "type": "hotspot"
            })
        
        coldspots = []
        for _, row in coldspots_df.iterrows():
            coldspots.append({
                "state": row['state'],
                "district": row['district'],
                "total_enrollment": int(row['total_enrollment']),
                "enrollment_density": round(float(row['enrollment_density']), 2),
                "z_score": round(float(row['z_score']), 2),
                "type": "coldspot"
            })
        
        return {
            "hotspots": hotspots,
            "coldspots": coldspots,
            "mean_density": round(mean_density, 2),
            "std_density": round(std_density, 2),
            "methodology": "Hotspots identified using enrollment density (enrollment per pincode) with z-score analysis"
        }
    
    def get_pincode_distribution(self, state: Optional[str] = None, district: Optional[str] = None) -> Dict[str, Any]:
        """Get pincode-level distribution"""
        enrollment_df = self.data_loader.get_enrollment_data()
        
        if enrollment_df.empty:
            return {"data": [], "total_count": 0}
        
        df = enrollment_df.copy()
        
        # Filter
        if state:
            df = df[df['state'] == state]
        if district:
            df = df[df['district'] == district]
        
        # Aggregate by pincode
        pincode_data = df.groupby(['state', 'district', 'pincode']).agg({
            'age_0_5': 'sum',
            'age_5_17': 'sum',
            'age_18_greater': 'sum'
        }).reset_index()
        
        pincode_data['total'] = (
            pincode_data['age_0_5'] + 
            pincode_data['age_5_17'] + 
            pincode_data['age_18_greater']
        )
        
        # Sort and limit
        pincode_data = pincode_data.sort_values('total', ascending=False).head(100)
        
        data = []
        for _, row in pincode_data.iterrows():
            data.append({
                "state": row['state'],
                "district": row['district'],
                "pincode": int(row['pincode']),
                "total_enrollment": int(row['total']),
                "age_0_5": int(row['age_0_5']),
                "age_5_17": int(row['age_5_17']),
                "age_18_plus": int(row['age_18_greater'])
            })
        
        return {"data": data, "total_count": len(data)}
    
    def get_state_map_data(self) -> List[Dict[str, Any]]:
        """Get data formatted for India state map visualization"""
        state_data = self.get_state_enrollment()
        
        # Map state names to standardized IDs for common India map libraries
        # This mapping can be extended based on the specific map library used
        state_name_map = {
            "Andhra Pradesh": "AP",
            "Arunachal Pradesh": "AR",
            "Assam": "AS",
            "Bihar": "BR",
            "Chhattisgarh": "CT",
            "Goa": "GA",
            "Gujarat": "GJ",
            "Haryana": "HR",
            "Himachal Pradesh": "HP",
            "Jharkhand": "JH",
            "Karnataka": "KA",
            "Kerala": "KL",
            "Madhya Pradesh": "MP",
            "Maharashtra": "MH",
            "Manipur": "MN",
            "Meghalaya": "ML",
            "Mizoram": "MZ",
            "Nagaland": "NL",
            "Odisha": "OR",
            "Punjab": "PB",
            "Rajasthan": "RJ",
            "Sikkim": "SK",
            "Tamil Nadu": "TN",
            "Telangana": "TG",
            "Tripura": "TR",
            "Uttar Pradesh": "UP",
            "Uttarakhand": "UT",
            "West Bengal": "WB",
            "Delhi": "DL",
            "Jammu and Kashmir": "JK",
            "Ladakh": "LA",
            "Puducherry": "PY",
            "Andaman and Nicobar Islands": "AN",
            "Chandigarh": "CH",
            "Dadra and Nagar Haveli and Daman and Diu": "DN",
            "Lakshadweep": "LD"
        }
        
        map_data = []
        for item in state_data['data']:
            state_name = item['state']
            state_code = state_name_map.get(state_name, state_name[:2].upper())
            
            map_data.append({
                "id": state_code,
                "state": state_name,
                "value": item['total_enrollment'],
                "enrollment": item['total_enrollment'],
                "biometric": item['total_biometric'],
                "demographic": item['total_demographic'],
                "districts": item['district_count']
            })
        
        return map_data


# Singleton instance
geographic_service = GeographicService()


def get_geographic_service() -> GeographicService:
    """Get geographic service instance"""
    return geographic_service
