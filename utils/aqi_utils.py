"""
AeroGuard - Air Quality Index Utilities
WHO-based PM2.5 risk classification and health advisory system
"""

def calculate_aqi(pm25):
    """
    Calculate Air Quality Index from PM2.5 concentration
    Based on US EPA AQI formula
    
    Args:
        pm25: PM2.5 concentration in µg/m³
        
    Returns:
        AQI value (0-500+)
    """
    # AQI breakpoints (PM2.5, AQI)
    breakpoints = [
        (0.0, 12.0, 0, 50),
        (12.1, 35.4, 51, 100),
        (35.5, 55.4, 101, 150),
        (55.5, 150.4, 151, 200),
        (150.5, 250.4, 201, 300),
        (250.5, 350.4, 301, 400),
        (350.5, 500.4, 401, 500),
    ]
    
    for bp_lo, bp_hi, aqi_lo, aqi_hi in breakpoints:
        if bp_lo <= pm25 <= bp_hi:
            # Linear interpolation formula
            aqi = ((aqi_hi - aqi_lo) / (bp_hi - bp_lo)) * (pm25 - bp_lo) + aqi_lo
            return round(aqi)
    
    # If PM2.5 exceeds highest breakpoint
    if pm25 > 500.4:
        return 500
    return 0


def get_risk_category(pm25):
    """
    Classify PM2.5 into WHO/EPA risk categories
    
    Args:
        pm25: PM2.5 concentration in µg/m³
        
    Returns:
        Risk category string
    """
    if pm25 <= 50:
        return "Good"
    elif pm25 <= 100:
        return "Moderate"
    elif pm25 <= 150:
        return "Unhealthy for Sensitive Groups"
    elif pm25 <= 200:
        return "Unhealthy"
    elif pm25 <= 300:
        return "Very Unhealthy"
    else:
        return "Hazardous"


def get_risk_color(category):
    """
    Get color code for risk category
    
    Args:
        category: Risk category string
        
    Returns:
        Hex color code
    """
    color_map = {
        "Good": "#00E400",
        "Moderate": "#FFFF00",
        "Unhealthy for Sensitive Groups": "#FF7E00",
        "Unhealthy": "#FF0000",
        "Very Unhealthy": "#8F3F97",
        "Hazardous": "#7E0023"
    }
    return color_map.get(category, "#808080")


def get_health_advisory(category, persona="general"):
    """
    Get health advisory message based on risk category and user persona
    
    Args:
        category: Risk category string
        persona: User persona ('children_elderly', 'outdoor_workers', 'general')
        
    Returns:
        Health advisory message
    """
    advisories = {
        "Good": {
            "general": "Air quality is satisfactory. Enjoy outdoor activities!",
            "children_elderly": "Perfect conditions for outdoor activities.",
            "outdoor_workers": "Ideal conditions for outdoor work."
        },
        "Moderate": {
            "general": "Air quality is acceptable. Unusually sensitive people should consider reducing prolonged outdoor exertion.",
            "children_elderly": "Consider reducing prolonged outdoor activities.",
            "outdoor_workers": "Take regular breaks if working outdoors for extended periods."
        },
        "Unhealthy for Sensitive Groups": {
            "general": "Sensitive groups should reduce outdoor activities. Others can continue normally.",
            "children_elderly": "Limit outdoor activities and stay indoors when possible.",
            "outdoor_workers": "Reduce intensity and duration of outdoor work. Take frequent breaks."
        },
        "Unhealthy": {
            "general": "Everyone should reduce prolonged outdoor exertion.",
            "children_elderly": "Avoid outdoor activities. Stay indoors with air purification.",
            "outdoor_workers": "Minimize outdoor work. Use respiratory protection if necessary."
        },
        "Very Unhealthy": {
            "general": "Everyone should avoid prolonged outdoor exertion. Stay indoors.",
            "children_elderly": "Stay indoors. Use air purifier. Avoid all outdoor exposure.",
            "outdoor_workers": "Cancel outdoor work if possible. Use N95/N99 masks if unavoidable."
        },
        "Hazardous": {
            "general": "Emergency conditions. Everyone should avoid all outdoor activities.",
            "children_elderly": "Health emergency. Stay indoors with sealed windows and air purification.",
            "outdoor_workers": "Do not work outdoors under any circumstances."
        }
    }
    
    return advisories.get(category, {}).get(persona, "No advisory available.")


def get_risk_emoji(category):
    """
    Get emoji representation for risk category
    
    Args:
        category: Risk category string
        
    Returns:
        Emoji string
    """
    emoji_map = {
        "Good": "😊",
        "Moderate": "😐",
        "Unhealthy for Sensitive Groups": "😷",
        "Unhealthy": "😟",
        "Very Unhealthy": "🚨",
        "Hazardous": "☠️"
    }
    return emoji_map.get(category, "❓")
