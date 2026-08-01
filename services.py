"""
Business logic and service functions for Analytics Dashboard API
"""
from datetime import datetime
import uuid
from fastapi import Request
# from config import get_table_client


async def get_country_from_timezone(timezone: str) -> str:
    """
    Get country from user's timezone.
    
    Timezone format: "Continent/City" (e.g., "Europe/Paris", "America/New_York")
    
    Args:
        timezone: IANA timezone string
        
    Returns:
        Country name or "Unknown" if timezone cannot be mapped
    """
    # Mapping of timezones to countries
    timezone_country_map = {
        # Europe
        "Europe/London": "United Kingdom",
        "Europe/Paris": "France",
        "Europe/Berlin": "Germany",
        "Europe/Madrid": "Spain",
        "Europe/Rome": "Italy",
        "Europe/Amsterdam": "Netherlands",
        "Europe/Brussels": "Belgium",
        "Europe/Vienna": "Austria",
        "Europe/Prague": "Czech Republic",
        "Europe/Warsaw": "Poland",
        "Europe/Stockholm": "Sweden",
        "Europe/Oslo": "Norway",
        "Europe/Copenhagen": "Denmark",
        "Europe/Helsinki": "Finland",
        "Europe/Istanbul": "Turkey",
        "Europe/Moscow": "Russia",
        "Europe/Athens": "Greece",
        "Europe/Lisbon": "Portugal",
        "Europe/Dublin": "Ireland",
        "Europe/Zurich": "Switzerland",
        
        # Americas
        "America/New_York": "United States",
        "America/Chicago": "United States",
        "America/Denver": "United States",
        "America/Los_Angeles": "United States",
        "America/Anchorage": "United States",
        "Pacific/Honolulu": "United States",
        "America/Toronto": "Canada",
        "America/Vancouver": "Canada",
        "America/Mexico_City": "Mexico",
        "America/Sao_Paulo": "Brazil",
        "America/Buenos_Aires": "Argentina",
        "America/Chile": "Chile",
        "America/Bogota": "Colombia",
        
        # Asia
        "Asia/Tokyo": "Japan",
        "Asia/Seoul": "South Korea",
        "Asia/Shanghai": "China",
        "Asia/Hong_Kong": "Hong Kong",
        "Asia/Singapore": "Singapore",
        "Asia/Bangkok": "Thailand",
        "Asia/Jakarta": "Indonesia",
        "Asia/Manila": "Philippines",
        "Asia/Kolkata": "India",
        "Asia/Dubai": "United Arab Emirates",
        "Asia/Tehran": "Iran",
        
        # Oceania
        "Australia/Sydney": "Australia",
        "Australia/Melbourne": "Australia",
        "Australia/Brisbane": "Australia",
        "Australia/Perth": "Australia",
        "Pacific/Auckland": "New Zealand",
        "Pacific/Fiji": "Fiji",
        
        # Africa
        "Africa/Cairo": "Egypt",
        "Africa/Johannesburg": "South Africa",
        "Africa/Lagos": "Nigeria",
        "Africa/Nairobi": "Kenya",
    }
    
    country = timezone_country_map.get(timezone, None)
    
    if country:
        print(f"✓ Timezone '{timezone}' resolved to country: {country}")
        return country
    
    # Fallback: try to extract region from timezone (e.g., "Europe/Paris" -> try "Europe")
    if "/" in timezone:
        region = timezone.split("/")[0]
        print(f"ℹ Timezone '{timezone}' not in map, region: {region}")
    
    print(f"⚠ Could not map timezone '{timezone}' to country")
    return "Unknown"


def get_client_ip(request: Request) -> str:
    """
    Extract the actual client IP address from the request.
    
    Checks X-Forwarded-For header first (for proxied requests),
    falls back to direct connection IP.
    
    Args:
        request: FastAPI Request object
        
    Returns:
        Client IP address as string
    """
    print(f"Extracting client IP from request headers: {request.headers}")
    # Check for X-Forwarded-For header (proxied requests)
    if "x-forwarded-for" in request.headers:
        # X-Forwarded-For can contain multiple IPs, take the first one
        return request.headers["x-forwarded-for"].split(",")[0].strip()
    
    # Check for X-Real-IP header (nginx)
    if "x-real-ip" in request.headers:
        return request.headers["x-real-ip"]
    
    # Fall back to direct connection IP
    return request.client.host if request.client else "0.0.0.0"


async def get_country_from_coordinates(latitude: float, longitude: float) -> str:
    """
    Get country from geographic coordinates using reverse geocoding.
    
    Uses OpenStreetMap Nominatim API for reverse geocoding.
    
    Args:
        latitude: User's latitude
        longitude: User's longitude
        
    Returns:
        Country name or "Unknown" if lookup fails
    """
    try:
        import httpx
        async with httpx.AsyncClient() as client:
            # Use Nominatim reverse geocoding API
            response = await client.get(
                f"https://nominatim.openstreetmap.org/reverse",
                params={
                    "lat": latitude,
                    "lon": longitude,
                    "format": "json",
                    "zoom": 10,
                    "addressdetails": 1
                },
                timeout=3.0,
                headers={"User-Agent": "analytics-dashboard/1.0"}
            )
            if response.status_code == 200:
                data = response.json()
                country = data.get("address", {}).get("country", "Unknown")
                print(f"✓ Coordinates ({latitude}, {longitude}) resolved to country: {country}")
                return country
    except Exception as e:
        print(f"Error getting country from coordinates ({latitude}, {longitude}): {e}")
    return "Unknown"


async def get_country_from_ip(ip: str, accept_language: str = None) -> str:
    """
    Get country from IP address using geolocation API.
    
    For localhost/127.0.0.1, returns "Unknown" - use browser Geolocation API instead.
    For real IPs, uses ip-api.com geolocation.
    
    Args:
        ip: IP address to geolocate
        accept_language: Unused (browser Geolocation API is preferred for accurate detection)
        
    Returns:
        Country name or "Unknown" if lookup fails
    """
    # Handle localhost - cannot geolocate
    # if ip in ("127.0.0.1", "localhost", "0.0.0.0"):
    #     print("ℹ Local development - Use browser Geolocation API for accurate country detection")
    #     return "Unknown"
    
    # Real IP - use geolocation API
    try:
        import httpx
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"http://ip-api.com/json/{ip}",
                timeout=2.0
            )
            if response.status_code == 200:
                data = response.json()
                print(f"IP {ip} resolved to country: {data.get('country', 'Unknown')}")
                return data.get("country", "Unknown")
    except Exception as e:
        print(f"Error getting country for IP {ip}: {e}")
    return "Unknown"


# async def save_analytics_to_azure(country: str, ip: str) -> bool:
#     """
#     Save analytics data to Azure Table Storage
#     
#     Args:
#         country: Country name
#         ip: Client IP address
#         
#     Returns:
#         True if successful, False otherwise
#     """
#     try:
#         table_client = get_table_client()
#         
#         # Create entity with country as partition key
#         # and a unique row key based on timestamp + UUID
#         timestamp = datetime.utcnow()
#         row_key = f"{timestamp.isoformat()}#{uuid.uuid4().hex[:8]}"
#         
#         entity = {
#             "PartitionKey": country,
#             "RowKey": row_key,
#             "timestamp": timestamp.isoformat(),
#             "ip": ip,
#             "country": country
#         }
#         
#         # Insert entity into table
#         table_client.create_entity(entity=entity)
#         print(f"✓ Visit recorded: {country} from {ip}")
#         return True
#     except Exception as e:
#         print(f"✗ Error saving visit to Azure Table: {e}")
#         return False
