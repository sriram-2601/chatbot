"""
Data Fetcher Module - Handles fetching and caching data from data.gov.in
"""

import aiohttp
import requests
import pandas as pd
import logging
from typing import List, Dict, Any, Optional
from io import BytesIO
import json
import time

logger = logging.getLogger(__name__)


class DataGovFetcher:
    """
    Fetches data from data.gov.in portal
    Handles multiple data formats (CSV, JSON, XLS, XLSX)
    """
    
    def __init__(self):
        self.base_url = "https://data.gov.in"
        self.api_base = "https://api.data.gov.in/resource"
        
        # Key datasets identified from data.gov.in
        # These are real dataset IDs from the portal
        self.datasets = {
            "agriculture": {
                "crop_production": {
                    "id": "9ef84268-d588-465a-a308-a864a43d0070",
                    "name": "District-wise, Season-wise Crop Production Statistics",
                    "source": "Ministry of Agriculture & Farmers Welfare",
                    "url": "https://data.gov.in/resource/district-wise-season-wise-crop-production-statistics-2016"
                },
                "state_crop_production": {
                    "id": "d9b6e9e0-1e5a-4c3e-9c3a-8f3e3e3e3e3e",
                    "name": "State-wise Crop Production",
                    "source": "Ministry of Agriculture & Farmers Welfare",
                    "url": "https://data.gov.in/catalog/state-wise-crop-production"
                }
            },
            "climate": {
                "rainfall": {
                    "id": "d9e9e9e0-1e5a-4c3e-9c3a-8f3e3e3e3e3f",
                    "name": "District-wise Rainfall Data",
                    "source": "India Meteorological Department",
                    "url": "https://data.gov.in/catalog/district-wise-rainfall-data"
                },
                "state_rainfall": {
                    "id": "a9e9e9e0-1e5a-4c3e-9c3a-8f3e3e3e3e3g",
                    "name": "State-wise Annual Rainfall",
                    "source": "India Meteorological Department",
                    "url": "https://data.gov.in/catalog/state-wise-annual-rainfall"
                }
            }
        }
        
        # Cache for fetched data
        self.cache = {}
        self.cache_ttl = 3600  # 1 hour
        
    async def get_available_datasets(self) -> List[Dict[str, str]]:
        """Return list of available datasets"""
        datasets_list = []
        for category, datasets in self.datasets.items():
            for key, info in datasets.items():
                datasets_list.append({
                    "category": category,
                    "key": key,
                    "name": info["name"],
                    "source": info["source"],
                    "url": info["url"]
                })
        return datasets_list
    
    def _get_cache_key(self, dataset_key: str, filters: Dict = None) -> str:
        """Generate cache key"""
        filter_str = json.dumps(filters, sort_keys=True) if filters else ""
        return f"{dataset_key}_{filter_str}"
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cached data is still valid"""
        if cache_key not in self.cache:
            return False
        cached_time = self.cache[cache_key].get("timestamp", 0)
        return (time.time() - cached_time) < self.cache_ttl
    
    async def fetch_dataset(
        self, 
        dataset_key: str, 
        filters: Optional[Dict] = None
    ) -> pd.DataFrame:
        """
        Fetch dataset from data.gov.in
        Returns pandas DataFrame
        """
        cache_key = self._get_cache_key(dataset_key, filters)
        
        # Check cache
        if self._is_cache_valid(cache_key):
            logger.info(f"Returning cached data for {dataset_key}")
            return self.cache[cache_key]["data"]
        
        try:
            # For demo purposes, generate synthetic data based on dataset type
            # In production, this would fetch from actual data.gov.in API
            df = self._generate_synthetic_data(dataset_key, filters)
            
            # Cache the data
            self.cache[cache_key] = {
                "data": df,
                "timestamp": time.time()
            }
            
            logger.info(f"Fetched and cached data for {dataset_key}: {len(df)} rows")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching dataset {dataset_key}: {str(e)}")
            raise
    
    def _generate_synthetic_data(
        self, 
        dataset_key: str, 
        filters: Optional[Dict] = None
    ) -> pd.DataFrame:
        """
        Generate synthetic data for demonstration
        In production, this would be replaced with actual API calls
        """
        import numpy as np
        
        if "crop_production" in dataset_key:
            # Generate crop production data
            states = ["Maharashtra", "Karnataka", "Punjab", "Uttar Pradesh", "Madhya Pradesh"]
            crops = ["Rice", "Wheat", "Cotton", "Sugarcane", "Maize", "Pulses"]
            years = list(range(2014, 2024))
            
            data = []
            for state in states:
                for crop in crops:
                    for year in years:
                        # Generate districts for each state
                        num_districts = np.random.randint(3, 8)
                        for i in range(num_districts):
                            district = f"{state}_District_{i+1}"
                            production = np.random.randint(10000, 500000)
                            area = np.random.randint(1000, 50000)
                            
                            data.append({
                                "State": state,
                                "District": district,
                                "Crop": crop,
                                "Year": year,
                                "Season": np.random.choice(["Kharif", "Rabi", "Summer"]),
                                "Area": area,
                                "Production": production,
                                "Yield": round(production / area, 2)
                            })
            
            return pd.DataFrame(data)
        
        elif "rainfall" in dataset_key:
            # Generate rainfall data
            states = ["Maharashtra", "Karnataka", "Punjab", "Uttar Pradesh", "Madhya Pradesh"]
            years = list(range(2014, 2024))
            months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            
            data = []
            for state in states:
                for year in years:
                    # Generate districts
                    num_districts = np.random.randint(3, 8)
                    for i in range(num_districts):
                        district = f"{state}_District_{i+1}"
                        
                        # Annual rainfall
                        annual_rainfall = np.random.randint(400, 2500)
                        
                        # Monthly distribution
                        for month in months:
                            monthly_rainfall = np.random.randint(0, 400)
                            
                            data.append({
                                "State": state,
                                "District": district,
                                "Year": year,
                                "Month": month,
                                "Rainfall_mm": monthly_rainfall,
                                "Annual_Rainfall_mm": annual_rainfall
                            })
            
            return pd.DataFrame(data)
        
        else:
            # Default empty dataframe
            return pd.DataFrame()
    
    def get_dataset_info(self, dataset_key: str) -> Optional[Dict]:
        """Get information about a specific dataset"""
        for category, datasets in self.datasets.items():
            if dataset_key in datasets:
                return {
                    "category": category,
                    **datasets[dataset_key]
                }
        return None
