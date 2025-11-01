"""
Query Processor Module - Parses natural language questions and identifies required data
"""

import re
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)


class QueryProcessor:
    """
    Processes natural language queries to extract intent and parameters
    """
    
    def __init__(self):
        # Keywords for different query types
        self.comparison_keywords = ["compare", "versus", "vs", "difference between"]
        self.trend_keywords = ["trend", "over time", "historical", "decade", "years"]
        self.correlation_keywords = ["correlate", "relationship", "impact", "effect"]
        self.ranking_keywords = ["highest", "lowest", "top", "bottom", "most", "least"]
        self.policy_keywords = ["policy", "promote", "scheme", "arguments", "support"]
        
        # Indian states
        self.states = [
            "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
            "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka",
            "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram",
            "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
            "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal"
        ]
        
        # Common crops
        self.crops = [
            "rice", "wheat", "cotton", "sugarcane", "maize", "pulses", "jowar",
            "bajra", "barley", "gram", "tur", "groundnut", "soybean", "sunflower",
            "rapeseed", "mustard", "jute", "tea", "coffee", "rubber"
        ]
        
        # Crop types
        self.crop_types = {
            "drought-resistant": ["bajra", "jowar", "pulses", "groundnut"],
            "water-intensive": ["rice", "sugarcane", "cotton"],
            "cereals": ["rice", "wheat", "maize", "jowar", "bajra"],
            "cash crops": ["cotton", "sugarcane", "jute", "tea", "coffee"]
        }
        
        # Geographic regions
        self.regions = {
            "Northern India": ["Punjab", "Haryana", "Himachal Pradesh", "Uttarakhand", "Uttar Pradesh"],
            "Southern India": ["Karnataka", "Tamil Nadu", "Kerala", "Andhra Pradesh", "Telangana"],
            "Eastern India": ["West Bengal", "Bihar", "Jharkhand", "Odisha", "Assam"],
            "Western India": ["Maharashtra", "Gujarat", "Rajasthan", "Goa"],
            "Central India": ["Madhya Pradesh", "Chhattisgarh"]
        }
    
    def parse_question(self, question: str) -> Dict[str, Any]:
        """
        Parse natural language question and extract intent
        """
        question_lower = question.lower()
        
        intent = {
            "original_question": question,
            "query_type": self._identify_query_type(question_lower),
            "entities": self._extract_entities(question_lower),
            "parameters": self._extract_parameters(question_lower),
            "time_range": self._extract_time_range(question_lower)
        }
        
        logger.info(f"Parsed intent: {intent}")
        return intent
    
    def _identify_query_type(self, question: str) -> str:
        """Identify the type of query"""
        if any(kw in question for kw in self.comparison_keywords):
            return "comparison"
        elif any(kw in question for kw in self.trend_keywords):
            return "trend_analysis"
        elif any(kw in question for kw in self.correlation_keywords):
            return "correlation"
        elif any(kw in question for kw in self.ranking_keywords):
            return "ranking"
        elif any(kw in question for kw in self.policy_keywords):
            return "policy_analysis"
        else:
            return "general_query"
    
    def _extract_entities(self, question: str) -> Dict[str, List[str]]:
        """Extract entities like states, crops, regions"""
        entities = {
            "states": [],
            "crops": [],
            "regions": [],
            "crop_types": []
        }
        
        # Extract states
        for state in self.states:
            if state.lower() in question:
                entities["states"].append(state)
        
        # Extract crops
        for crop in self.crops:
            if crop in question:
                entities["crops"].append(crop.capitalize())
        
        # Extract regions
        for region in self.regions.keys():
            if region.lower() in question:
                entities["regions"].append(region)
        
        # Extract crop types
        for crop_type in self.crop_types.keys():
            if crop_type in question:
                entities["crop_types"].append(crop_type)
        
        return entities
    
    def _extract_parameters(self, question: str) -> Dict[str, Any]:
        """Extract parameters like top N, last M years"""
        params = {}
        
        # Extract "top N" or "last N"
        top_match = re.search(r'top\s+(\d+)', question)
        if top_match:
            params["top_n"] = int(top_match.group(1))
        
        # Extract "last N years"
        years_match = re.search(r'last\s+(\d+)\s+(?:years?|available\s+years?)', question)
        if years_match:
            params["years"] = int(years_match.group(1))
        
        # Extract "decade"
        if "decade" in question:
            params["years"] = 10
        
        # Extract specific year
        year_match = re.search(r'\b(20\d{2})\b', question)
        if year_match:
            params["specific_year"] = int(year_match.group(1))
        
        # Extract "most recent"
        if "most recent" in question or "latest" in question:
            params["most_recent"] = True
        
        return params
    
    def _extract_time_range(self, question: str) -> Optional[Dict[str, int]]:
        """Extract time range from question"""
        time_range = {}
        
        # Check for "last N years"
        years_match = re.search(r'last\s+(\d+)\s+years?', question)
        if years_match:
            years = int(years_match.group(1))
            time_range["years"] = years
            time_range["end_year"] = 2023  # Current year
            time_range["start_year"] = 2023 - years + 1
        
        # Check for decade
        if "decade" in question:
            time_range["years"] = 10
            time_range["end_year"] = 2023
            time_range["start_year"] = 2014
        
        return time_range if time_range else None
    
    def identify_datasets(self, query_intent: Dict[str, Any]) -> List[str]:
        """
        Identify which datasets are needed to answer the question
        """
        datasets = []
        query_type = query_intent["query_type"]
        entities = query_intent["entities"]
        
        # Determine if we need agriculture data
        if entities["crops"] or entities["crop_types"] or "production" in query_intent["original_question"].lower():
            datasets.append("crop_production")
        
        # Determine if we need climate data
        if "rainfall" in query_intent["original_question"].lower() or \
           "climate" in query_intent["original_question"].lower() or \
           query_type == "correlation":
            datasets.append("rainfall")
        
        # For policy analysis, we need both
        if query_type == "policy_analysis":
            datasets.extend(["crop_production", "rainfall"])
        
        # Remove duplicates
        datasets = list(set(datasets))
        
        logger.info(f"Identified datasets: {datasets}")
        return datasets
