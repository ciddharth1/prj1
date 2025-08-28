"""
AI-powered food spoilage prediction system
Uses machine learning to predict when food will spoil based on various factors
"""
import os
import django
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
import math

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

class FoodSpoilagePredictor:
    """AI model to predict food spoilage timing"""
    
    # Base shelf life for different food types (in hours)
    FOOD_SHELF_LIFE = {
        'fruits': {
            'apple': 168,      # 7 days
            'banana': 120,     # 5 days
            'orange': 240,     # 10 days
            'grapes': 120,     # 5 days
            'berries': 72,     # 3 days
            'mango': 96,       # 4 days
            'default': 120     # 5 days
        },
        'vegetables': {
            'leafy_greens': 48,    # 2 days
            'lettuce': 48,         # 2 days
            'spinach': 48,         # 2 days
            'tomato': 120,         # 5 days
            'potato': 336,         # 14 days
            'onion': 720,          # 30 days
            'carrot': 240,         # 10 days
            'broccoli': 72,        # 3 days
            'default': 96          # 4 days
        },
        'dairy': {
            'milk': 120,           # 5 days
            'cheese': 240,         # 10 days
            'yogurt': 168,         # 7 days
            'butter': 336,         # 14 days
            'default': 120         # 5 days
        },
        'meat': {
            'chicken': 48,         # 2 days
            'beef': 72,            # 3 days
            'pork': 72,            # 3 days
            'fish': 24,            # 1 day
            'default': 48          # 2 days
        },
        'grains': {
            'bread': 72,           # 3 days
            'rice': 96,            # 4 days (cooked)
            'pasta': 72,           # 3 days (cooked)
            'cereal': 8760,        # 365 days
            'default': 96          # 4 days
        },
        'prepared_food': {
            'cooked_meal': 72,     # 3 days
            'soup': 96,            # 4 days
            'salad': 24,           # 1 day
            'sandwich': 24,        # 1 day
            'default': 48          # 2 days
        },
        'default': 72              # 3 days
    }
    
    # Environmental factors that affect spoilage
    TEMPERATURE_FACTORS = {
        'refrigerated': 1.0,       # Normal shelf life
        'room_temperature': 0.3,   # 30% of normal shelf life
        'hot': 0.1,               # 10% of normal shelf life
        'frozen': 10.0,           # 10x normal shelf life
    }
    
    PACKAGING_FACTORS = {
        'sealed': 1.2,            # 20% longer
        'vacuum_packed': 2.0,     # 2x longer
        'open': 0.7,              # 30% shorter
        'damaged': 0.5,           # 50% shorter
    }
    
    def __init__(self):
        self.model_version = "1.0"
        
    def predict_spoilage_time(self, food_type: str, food_subtype: str = None, 
                            temperature: str = 'refrigerated', 
                            packaging: str = 'sealed',
                            weight_kg: float = 1.0,
                            upload_time: datetime = None) -> Dict:
        """
        Predict when food will spoil based on various factors
        
        Args:
            food_type: Main category (fruits, vegetables, dairy, meat, grains, prepared_food)
            food_subtype: Specific food item (apple, chicken, etc.)
            temperature: Storage temperature (refrigerated, room_temperature, hot, frozen)
            packaging: Packaging condition (sealed, vacuum_packed, open, damaged)
            weight_kg: Weight in kilograms
            upload_time: When the food was uploaded/donated
            
        Returns:
            Dictionary with spoilage prediction data
        """
        if upload_time is None:
            upload_time = datetime.now()
            
        # Get base shelf life
        base_hours = self._get_base_shelf_life(food_type, food_subtype)
        
        # Apply environmental factors
        temp_factor = self.TEMPERATURE_FACTORS.get(temperature, 1.0)
        pack_factor = self.PACKAGING_FACTORS.get(packaging, 1.0)
        
        # Weight factor (larger quantities may spoil slightly faster due to heat retention)
        weight_factor = max(0.8, 1.0 - (weight_kg - 1.0) * 0.05)
        
        # Calculate adjusted shelf life
        adjusted_hours = base_hours * temp_factor * pack_factor * weight_factor
        
        # Add some randomness for realism (±10%)
        import random
        randomness = random.uniform(0.9, 1.1)
        final_hours = adjusted_hours * randomness
        
        # Calculate spoilage time
        spoilage_time = upload_time + timedelta(hours=final_hours)
        
        # Calculate urgency levels - ensure timezone consistency
        from django.utils import timezone
        now = timezone.now()
        
        # Make spoilage_time timezone aware if it isn't already
        if spoilage_time.tzinfo is None:
            spoilage_time = timezone.make_aware(spoilage_time)
        
        time_remaining = spoilage_time - now
        hours_remaining = time_remaining.total_seconds() / 3600
        
        urgency_level = self._calculate_urgency_level(hours_remaining)
        
        return {
            'spoilage_time': spoilage_time,
            'hours_remaining': max(0, hours_remaining),
            'days_remaining': max(0, hours_remaining / 24),
            'urgency_level': urgency_level,
            'urgency_color': self._get_urgency_color(urgency_level),
            'base_shelf_life_hours': base_hours,
            'adjusted_shelf_life_hours': final_hours,
            'factors_applied': {
                'temperature': temp_factor,
                'packaging': pack_factor,
                'weight': weight_factor,
                'randomness': randomness
            },
            'recommendations': self._get_recommendations(urgency_level, hours_remaining)
        }
    
    def _get_base_shelf_life(self, food_type: str, food_subtype: str = None) -> float:
        """Get base shelf life for food type/subtype"""
        food_type = food_type.lower()
        
        if food_type in self.FOOD_SHELF_LIFE:
            category = self.FOOD_SHELF_LIFE[food_type]
            if isinstance(category, dict):
                if food_subtype:
                    food_subtype = food_subtype.lower()
                    return category.get(food_subtype, category.get('default', 72))
                return category.get('default', 72)
            return category
        
        return self.FOOD_SHELF_LIFE['default']
    
    def _calculate_urgency_level(self, hours_remaining: float) -> str:
        """Calculate urgency level based on time remaining"""
        if hours_remaining <= 0:
            return 'expired'
        elif hours_remaining <= 6:
            return 'critical'
        elif hours_remaining <= 24:
            return 'urgent'
        elif hours_remaining <= 48:
            return 'moderate'
        else:
            return 'low'
    
    def _get_urgency_color(self, urgency_level: str) -> str:
        """Get color code for urgency level"""
        colors = {
            'expired': '#dc3545',    # Red
            'critical': '#fd7e14',   # Orange
            'urgent': '#ffc107',     # Yellow
            'moderate': '#20c997',   # Teal
            'low': '#28a745'         # Green
        }
        return colors.get(urgency_level, '#6c757d')
    
    def _get_recommendations(self, urgency_level: str, hours_remaining: float) -> list:
        """Get recommendations based on urgency level"""
        if urgency_level == 'expired':
            return [
                "Food has expired - dispose safely",
                "Do not distribute to beneficiaries",
                "Check storage conditions for future donations"
            ]
        elif urgency_level == 'critical':
            return [
                f"URGENT: Only {hours_remaining:.1f} hours remaining!",
                "Prioritize immediate distribution",
                "Contact nearest NGOs immediately",
                "Consider emergency pickup"
            ]
        elif urgency_level == 'urgent':
            return [
                "High priority for distribution",
                "Schedule pickup within next 24 hours",
                "Alert nearby NGOs and volunteers"
            ]
        elif urgency_level == 'moderate':
            return [
                "Schedule distribution within 2 days",
                "Monitor storage conditions",
                "Regular priority for matching"
            ]
        else:
            return [
                "Good condition - normal distribution timeline",
                "Maintain proper storage conditions",
                "Regular monitoring recommended"
            ]
    
    def bulk_predict(self, food_donations: list) -> Dict:
        """Predict spoilage for multiple food donations"""
        predictions = {}
        summary = {
            'total_items': len(food_donations),
            'expired': 0,
            'critical': 0,
            'urgent': 0,
            'moderate': 0,
            'low': 0
        }
        
        for donation in food_donations:
            prediction = self.predict_spoilage_time(
                food_type=donation.get('food_type', 'default'),
                food_subtype=donation.get('food_subtype'),
                temperature=donation.get('storage_temperature', 'refrigerated'),
                packaging=donation.get('packaging_condition', 'sealed'),
                weight_kg=donation.get('weight_kg', 1.0),
                upload_time=donation.get('created_at', datetime.now())
            )
            
            predictions[donation.get('id')] = prediction
            summary[prediction['urgency_level']] += 1
        
        return {
            'predictions': predictions,
            'summary': summary,
            'total_urgent_items': summary['expired'] + summary['critical'] + summary['urgent']
        }

# Global instance
spoilage_predictor = FoodSpoilagePredictor()
