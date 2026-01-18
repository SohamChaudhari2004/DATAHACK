"""
Data Loader Service
Handles loading and caching of Aadhaar CSV datasets
"""
import os
import pandas as pd
from functools import lru_cache
from typing import Optional, Dict
import logging

logger = logging.getLogger(__name__)


class DataLoader:
    """
    Singleton service for loading and caching Aadhaar datasets
    """
    _instance = None
    _data_cache: Dict[str, pd.DataFrame] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        # Get the dataset path - go up from backend/app/services to UIDAI_DATA/dataset
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.base_path = os.path.abspath(os.path.join(current_dir, "..", "..", "..", "..", "dataset"))
        
        # Define data directories
        self.biometric_dir = os.path.join(self.base_path, "api_data_aadhar_biometric")
        self.demographic_dir = os.path.join(self.base_path, "api_data_aadhar_demographic")
        self.enrollment_dir = os.path.join(self.base_path, "api_data_aadhar_enrolment")
        
        self._initialized = True
        logger.info(f"DataLoader initialized with base path: {self.base_path}")
    
    def _load_csv_files(self, directory: str) -> pd.DataFrame:
        """Load and concatenate all CSV files from a directory"""
        if directory in self._data_cache:
            return self._data_cache[directory]
        
        logger.info(f"Loading CSV files from: {directory}")
        
        if not os.path.exists(directory):
            logger.error(f"Directory not found: {directory}")
            return pd.DataFrame()
        
        csv_files = [f for f in os.listdir(directory) if f.endswith('.csv')]
        
        if not csv_files:
            logger.warning(f"No CSV files found in: {directory}")
            return pd.DataFrame()
        
        dfs = []
        for file in csv_files:
            filepath = os.path.join(directory, file)
            try:
                df = pd.read_csv(filepath)
                dfs.append(df)
                logger.info(f"Loaded {file}: {len(df)} rows")
            except Exception as e:
                logger.error(f"Error loading {file}: {e}")
        
        if dfs:
            combined_df = pd.concat(dfs, ignore_index=True)
            # Convert date column if exists
            if 'date' in combined_df.columns:
                combined_df['date'] = pd.to_datetime(combined_df['date'], format='%d-%m-%Y', errors='coerce')
            
            self._data_cache[directory] = combined_df
            logger.info(f"Combined dataset: {len(combined_df)} total rows")
            return combined_df
        
        return pd.DataFrame()
    
    def get_biometric_data(self) -> pd.DataFrame:
        """Get biometric verification data"""
        return self._load_csv_files(self.biometric_dir)
    
    def get_demographic_data(self) -> pd.DataFrame:
        """Get demographic verification data"""
        return self._load_csv_files(self.demographic_dir)
    
    def get_enrollment_data(self) -> pd.DataFrame:
        """Get enrollment data"""
        return self._load_csv_files(self.enrollment_dir)
    
    def get_all_data(self) -> Dict[str, pd.DataFrame]:
        """Get all datasets"""
        return {
            'biometric': self.get_biometric_data(),
            'demographic': self.get_demographic_data(),
            'enrollment': self.get_enrollment_data()
        }
    
    def get_sample_data(self, dataset: str = 'enrollment', n: int = 1000) -> pd.DataFrame:
        """Get a sample of data for quick testing"""
        if dataset == 'biometric':
            df = self.get_biometric_data()
        elif dataset == 'demographic':
            df = self.get_demographic_data()
        else:
            df = self.get_enrollment_data()
        
        return df.head(n) if len(df) > n else df
    
    def get_states(self) -> list:
        """Get list of unique states"""
        df = self.get_enrollment_data()
        if 'state' in df.columns:
            return sorted(df['state'].dropna().unique().tolist())
        return []
    
    def get_districts(self, state: Optional[str] = None) -> list:
        """Get list of unique districts, optionally filtered by state"""
        df = self.get_enrollment_data()
        if 'district' in df.columns:
            if state and 'state' in df.columns:
                df = df[df['state'] == state]
            return sorted(df['district'].dropna().unique().tolist())
        return []
    
    def clear_cache(self):
        """Clear the data cache"""
        self._data_cache.clear()
        logger.info("Data cache cleared")


# Singleton instance
data_loader = DataLoader()


def get_data_loader() -> DataLoader:
    """Get the DataLoader singleton instance"""
    return data_loader
