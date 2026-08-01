"""
API routes and endpoints for Visit Tracker API
"""
from fastapi import APIRouter, Request
from fastapi.responses import FileResponse
from datetime import datetime, timezone
# from services import get_country_from_ip, save_analytics_to_azure
from services import get_country_from_ip, get_country_from_timezone, get_client_ip

router = APIRouter()


@router.get("/", include_in_schema=False)
async def serve_index(request: Request):
    """Serve the analytics dashboard HTML
    
    This endpoint:
    1. Serves the dashboard HTML page
    2. JavaScript in the page detects user's timezone
    3. Timezone is used to determine country
    """
    # Serve the dashboard
    return FileResponse("static/index.html", media_type="text/html")


@router.get("/api/health", status_code=200)
async def health_check():
    """
    Health check endpoint - responds with 200 OK
    
    Returns:
        Status information and timestamp
    """
    return {
        "status": "healthy",
        "service": "analytics-dashboard",
        "timestamp": datetime.now(timezone.utc).timestamp()
    }


@router.get("/api/stats")
async def get_stats():
    """
    Get visit statistics (placeholder)
    
    Returns:
        Message indicating stats endpoint availability
        
    Note:
        Full implementation requires aggregating data from Azure Storage
    """
    return {
        "message": "Stats endpoint",
        "note": "Implement aggregation logic based on Azure Storage data",
        "endpoint": "/api/stats"
    }


@router.post("/api/timezone")
async def set_timezone(timezone: str):
    """
    Accept browser-provided timezone and get country.
    
    Called from browser's Intl API.
    
    Args:
        timezone: Browser's IANA timezone (e.g., "Europe/Paris")
        
    Returns:
        Country derived from timezone
    """
    country = await get_country_from_timezone(timezone)
    return {
        "country": country,
        "timezone": timezone
    }
