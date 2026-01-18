"""
Forecast Service
Time series forecasting for Aadhaar enrollment predictions
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from .data_loader import get_data_loader
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class ForecastService:
    """Service for enrollment forecasting"""
    
    def __init__(self):
        self.data_loader = get_data_loader()
        self._prophet_available = False
        self._check_prophet()
    
    def _check_prophet(self):
        """Check if Prophet is available"""
        try:
            from prophet import Prophet
            self._prophet_available = True
            logger.info("Prophet is available for forecasting")
        except ImportError:
            logger.warning("Prophet not available, using simple forecasting methods")
            self._prophet_available = False
    
    def get_enrollment_forecast(self, periods: int = 30, state: Optional[str] = None) -> Dict[str, Any]:
        """Generate enrollment forecast for next N periods (days)"""
        enrollment_df = self.data_loader.get_enrollment_data()
        
        if enrollment_df.empty or 'date' not in enrollment_df.columns:
            return {
                "forecasts": [],
                "model_info": {"error": "Insufficient data for forecasting"},
                "historical_data": []
            }
        
        df = enrollment_df.copy()
        
        # Filter by state if specified
        if state:
            df = df[df['state'] == state]
        
        # Prepare daily data
        df['total'] = df['age_0_5'] + df['age_5_17'] + df['age_18_greater']
        daily = df.groupby('date')['total'].sum().reset_index()
        daily = daily.sort_values('date')
        
        # Historical data
        historical = []
        for _, row in daily.iterrows():
            historical.append({
                "date": str(row['date'].date()) if pd.notna(row['date']) else "N/A",
                "value": int(row['total'])
            })
        
        if len(daily) < 3:
            return {
                "forecasts": [],
                "model_info": {"error": "Need at least 3 days of data for forecasting"},
                "historical_data": historical
            }
        
        if self._prophet_available:
            return self._prophet_forecast(daily, periods, historical)
        else:
            return self._simple_forecast(daily, periods, historical)
    
    def _prophet_forecast(self, daily: pd.DataFrame, periods: int, historical: List) -> Dict[str, Any]:
        """Generate forecast using Prophet"""
        try:
            from prophet import Prophet
            
            # Prepare data for Prophet
            prophet_df = daily.rename(columns={'date': 'ds', 'total': 'y'})
            prophet_df['ds'] = pd.to_datetime(prophet_df['ds'])
            
            # Create and fit model
            model = Prophet(
                yearly_seasonality=False,
                weekly_seasonality=True,
                daily_seasonality=False,
                interval_width=0.95
            )
            model.fit(prophet_df)
            
            # Make future dataframe
            future = model.make_future_dataframe(periods=periods)
            forecast = model.predict(future)
            
            # Get only future predictions
            last_date = prophet_df['ds'].max()
            future_forecast = forecast[forecast['ds'] > last_date]
            
            forecasts = []
            for _, row in future_forecast.iterrows():
                forecasts.append({
                    "date": str(row['ds'].date()),
                    "predicted_value": round(max(0, row['yhat']), 0),
                    "lower_bound": round(max(0, row['yhat_lower']), 0),
                    "upper_bound": round(max(0, row['yhat_upper']), 0)
                })
            
            return {
                "forecasts": forecasts,
                "model_info": {
                    "model": "Prophet",
                    "periods": periods,
                    "weekly_seasonality": True,
                    "confidence_interval": "95%"
                },
                "historical_data": historical
            }
        
        except Exception as e:
            logger.error(f"Prophet forecasting failed: {e}")
            return self._simple_forecast(daily, periods, historical)
    
    def _simple_forecast(self, daily: pd.DataFrame, periods: int, historical: List) -> Dict[str, Any]:
        """Generate simple forecast using moving average and trend"""
        try:
            values = daily['total'].values
            dates = daily['date'].values
            
            # Calculate moving average
            window = min(7, len(values))
            ma = np.mean(values[-window:])
            
            # Calculate trend (simple linear)
            if len(values) > 1:
                x = np.arange(len(values))
                coeffs = np.polyfit(x, values, 1)
                slope = coeffs[0]
            else:
                slope = 0
            
            # Calculate std for confidence intervals
            std = np.std(values) if len(values) > 1 else ma * 0.1
            
            # Generate forecasts
            last_date = pd.to_datetime(dates[-1])
            forecasts = []
            
            for i in range(1, periods + 1):
                forecast_date = last_date + timedelta(days=i)
                # Forecast = moving average + trend adjustment
                predicted = ma + (slope * i * 0.5)  # Dampened trend
                predicted = max(0, predicted)
                
                forecasts.append({
                    "date": str(forecast_date.date()),
                    "predicted_value": round(predicted, 0),
                    "lower_bound": round(max(0, predicted - 1.96 * std), 0),
                    "upper_bound": round(predicted + 1.96 * std, 0)
                })
            
            return {
                "forecasts": forecasts,
                "model_info": {
                    "model": "Moving Average with Trend",
                    "periods": periods,
                    "window": window,
                    "trend_slope": round(slope, 2),
                    "confidence_interval": "95% (approximate)"
                },
                "historical_data": historical
            }
        
        except Exception as e:
            logger.error(f"Simple forecasting failed: {e}")
            return {
                "forecasts": [],
                "model_info": {"error": str(e)},
                "historical_data": historical
            }
    
    def get_at_risk_districts(self, threshold_percentile: float = 25) -> Dict[str, Any]:
        """Identify districts at risk of falling behind enrollment targets"""
        enrollment_df = self.data_loader.get_enrollment_data()
        
        if enrollment_df.empty:
            return {
                "at_risk_districts": [],
                "total_at_risk": 0,
                "methodology": "Unable to analyze - no data"
            }
        
        # Aggregate by district
        df = enrollment_df.copy()
        df['total'] = df['age_0_5'] + df['age_5_17'] + df['age_18_greater']
        
        district_stats = df.groupby(['state', 'district']).agg({
            'total': 'sum',
            'pincode': 'nunique',
            'date': 'nunique'
        }).reset_index()
        
        district_stats = district_stats.rename(columns={
            'total': 'current_enrollment',
            'pincode': 'pincode_count',
            'date': 'active_days'
        })
        
        # Calculate enrollment rate
        district_stats['daily_rate'] = district_stats['current_enrollment'] / district_stats['active_days']
        
        # Estimate 30-day projection
        district_stats['predicted_30_day'] = district_stats['daily_rate'] * 30
        
        # Calculate risk based on relative performance
        enrollment_threshold = district_stats['current_enrollment'].quantile(threshold_percentile / 100)
        rate_threshold = district_stats['daily_rate'].quantile(threshold_percentile / 100)
        
        # Risk score: lower enrollment + lower rate = higher risk
        max_enrollment = district_stats['current_enrollment'].max()
        max_rate = district_stats['daily_rate'].max()
        
        if max_enrollment > 0 and max_rate > 0:
            district_stats['enrollment_score'] = district_stats['current_enrollment'] / max_enrollment
            district_stats['rate_score'] = district_stats['daily_rate'] / max_rate
            district_stats['risk_score'] = 1 - (0.4 * district_stats['enrollment_score'] + 0.6 * district_stats['rate_score'])
        else:
            district_stats['risk_score'] = 0.5
        
        # Classify risk level
        def classify_risk(score):
            if score >= 0.7:
                return "HIGH"
            elif score >= 0.4:
                return "MEDIUM"
            else:
                return "LOW"
        
        district_stats['risk_level'] = district_stats['risk_score'].apply(classify_risk)
        
        # Get at-risk districts (top 20 by risk score)
        at_risk = district_stats.nlargest(20, 'risk_score')
        
        at_risk_list = []
        for _, row in at_risk.iterrows():
            at_risk_list.append({
                "state": row['state'],
                "district": row['district'],
                "current_enrollment": int(row['current_enrollment']),
                "predicted_enrollment": int(row['predicted_30_day']),
                "risk_level": row['risk_level'],
                "risk_score": round(float(row['risk_score']), 3)
            })
        
        return {
            "at_risk_districts": at_risk_list,
            "total_at_risk": len(at_risk_list),
            "methodology": f"Risk calculated based on enrollment volume (40%) and daily rate (60%). Districts in bottom {threshold_percentile}% flagged."
        }
    
    def get_state_forecast_comparison(self, top_n: int = 10) -> Dict[str, Any]:
        """Compare forecasts across top states"""
        enrollment_df = self.data_loader.get_enrollment_data()
        
        if enrollment_df.empty:
            return {"state_forecasts": []}
        
        df = enrollment_df.copy()
        df['total'] = df['age_0_5'] + df['age_5_17'] + df['age_18_greater']
        
        # Get top N states by enrollment
        state_totals = df.groupby('state')['total'].sum().nlargest(top_n)
        
        state_forecasts = []
        for state in state_totals.index:
            state_df = df[df['state'] == state]
            daily = state_df.groupby('date')['total'].sum()
            
            # Simple forecast for each state
            current_total = int(daily.sum())
            avg_daily = daily.mean()
            
            # 30-day projection
            projected_30 = avg_daily * 30
            
            state_forecasts.append({
                "state": state,
                "current_total": current_total,
                "avg_daily": round(float(avg_daily), 0),
                "projected_30_day": round(float(projected_30), 0),
                "growth_potential": "HIGH" if avg_daily > daily.median() else "MODERATE"
            })
        
        return {"state_forecasts": state_forecasts}


# Singleton instance
forecast_service = ForecastService()


def get_forecast_service() -> ForecastService:
    """Get forecast service instance"""
    return forecast_service
